import React, { useCallback, useEffect, useRef, useState } from 'react';
import { View, Text, StyleSheet, SafeAreaView, TouchableOpacity, ActivityIndicator, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import Header from '../components/Header';
import { VoiceScreenProps } from '../types';
import { Audio } from 'expo-av';
import * as FileSystem from 'expo-file-system';
import { WS_BASE_URL } from '../config/api';

const AUDIO_RESPONSE_PATH = FileSystem.cacheDirectory + 'voice-response.m4a';

const VoiceScreen: React.FC<VoiceScreenProps> = () => {
  const [isRecording, setIsRecording] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [recording, setRecording] = useState<Audio.Recording | null>(null);
  const [statusText, setStatusText] = useState<string>('Tap to start speaking');
  const websocketRef = useRef<WebSocket | null>(null);
  const [playbackObject, setPlaybackObject] = useState<Audio.Sound | null>(null);

  useEffect(() => {
    return () => {
      if (websocketRef.current) {
        try { websocketRef.current.close(); } catch {}
      }
      if (playbackObject) {
        playbackObject.unloadAsync().catch(() => {});
      }
    };
  }, [playbackObject]);

  const requestPermissions = useCallback(async () => {
    const permission = await Audio.requestPermissionsAsync();
    if (!permission.granted) {
      Alert.alert('Permission required', 'Microphone permission is needed to record audio.');
      return false;
    }
    return true;
  }, []);

  const startRecording = useCallback(async () => {
    try {
      const ok = await requestPermissions();
      if (!ok) return;

      setStatusText('Listening...');
      setIsRecording(true);

      await Audio.setAudioModeAsync({
        allowsRecordingIOS: true,
        playsInSilentModeIOS: true,
        staysActiveInBackground: false,
        shouldDuckAndroid: true,
        playThroughEarpieceAndroid: false,
      });

      const { recording } = await Audio.Recording.createAsync(
        Audio.RecordingOptionsPresets.HIGH_QUALITY
      );
      setRecording(recording);
    } catch (e) {
      setIsRecording(false);
      setStatusText('Failed to start recording');
      Alert.alert('Error', 'Could not start recording.');
    }
  }, [requestPermissions]);

  const stopRecording = useCallback(async () => {
    if (!recording) return;
    try {
      setStatusText('Finishing...');
      await recording.stopAndUnloadAsync();
      setIsRecording(false);

      const uri = recording.getURI();
      setRecording(null);
      if (!uri) {
        setStatusText('No audio captured');
        return;
      }

      setStatusText('Connecting...');
      const wsUrl = `${WS_BASE_URL}/v1/stream/ws`;
      console.log('Connecting to WebSocket:', wsUrl);
      const ws = new WebSocket(wsUrl);
      websocketRef.current = ws;
      
      // Add connection timeout
      const connectionTimeout = setTimeout(() => {
        if (ws.readyState === WebSocket.CONNECTING) {
          console.log('WebSocket connection timeout');
          setStatusText('Connection timeout');
          setIsStreaming(false);
          ws.close();
        }
      }, 10000); // 10 second timeout

      ws.onopen = async () => {
        try {
          clearTimeout(connectionTimeout);
          console.log('WebSocket connected successfully');
          setIsStreaming(true);
          setStatusText('Streaming audio...');

          // Read file as base64 and send in chunks as JSON messages
          const base64 = await FileSystem.readAsStringAsync(uri, { encoding: FileSystem.EncodingType.Base64 });
          const chunkSize = 64 * 1024; // 64KB base64 chunks
          const total = base64.length;
          let offset = 0;
          // Optional: send a start message to indicate format
          try {
            ws.send(JSON.stringify({ type: 'start', format: 'm4a', encoding: 'base64' }));
          } catch {}
          while (offset < total && ws.readyState === WebSocket.OPEN) {
            const chunk = base64.slice(offset, Math.min(offset + chunkSize, total));
            ws.send(JSON.stringify({ type: 'chunk', data: chunk }));
            offset += chunkSize;
          }
          if (ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'end' }));
            setStatusText('Awaiting response...');
          }
        } catch (err) {
          setStatusText('Stream failed');
          setIsStreaming(false);
          try { ws.close(); } catch {}
        }
      };

      ws.onmessage = async (event) => {
        try {
          const data = event.data as any;
          // Try JSON first
          if (typeof data === 'string') {
            try {
              const msg = JSON.parse(data);
              if (msg?.type === 'ready') {
                // server acknowledged
                return;
              }
              if (msg?.type === 'audio' && typeof msg.data === 'string') {
                // base64 audio payload
                await FileSystem.writeAsStringAsync(AUDIO_RESPONSE_PATH, msg.data, { encoding: FileSystem.EncodingType.Base64 });
                await playResponse(AUDIO_RESPONSE_PATH);
                setStatusText('Response played');
                setIsStreaming(false);
                try { ws.close(); } catch {}
                return;
              }
              if (msg?.type === 'error') {
                setStatusText('Server error');
                setIsStreaming(false);
                try { ws.close(); } catch {}
                return;
              }
            } catch {
              // If it's not JSON, assume it's base64 audio directly
              if (typeof data === 'string' && data.length > 0) {
                await FileSystem.writeAsStringAsync(AUDIO_RESPONSE_PATH, data, { encoding: FileSystem.EncodingType.Base64 });
                await playResponse(AUDIO_RESPONSE_PATH);
                setStatusText('Response played');
                setIsStreaming(false);
                try { ws.close(); } catch {}
                return;
              }
            }
          }
        } catch {
          setStatusText('Error handling response');
          setIsStreaming(false);
          try { ws.close(); } catch {}
        }
      };

      ws.onerror = (error) => {
        clearTimeout(connectionTimeout);
        console.log('WebSocket error:', error);
        setStatusText('Connection error');
        setIsStreaming(false);
      };
      ws.onclose = (event) => {
        clearTimeout(connectionTimeout);
        console.log('WebSocket closed:', event.code, event.reason);
        setIsStreaming(false);
      };
    } catch (e) {
      setIsRecording(false);
      setStatusText('Failed to finish recording');
    }
  }, [recording]);

  const playResponse = useCallback(async (filePath: string) => {
    try {
      if (playbackObject) {
        await playbackObject.stopAsync();
        await playbackObject.unloadAsync();
      }
      await Audio.setAudioModeAsync({
        allowsRecordingIOS: false,
        playsInSilentModeIOS: true,
      });
      const { sound } = await Audio.Sound.createAsync({ uri: filePath }, { shouldPlay: true });
      setPlaybackObject(sound);
    } catch (e) {
      Alert.alert('Playback Error', 'Could not play the response audio.');
    }
  }, [playbackObject]);

  const onPressMic = useCallback(() => {
    if (isRecording) {
      stopRecording();
    } else if (!isStreaming) {
      startRecording();
    }
  }, [isRecording, isStreaming, startRecording, stopRecording]);

  return (
    <SafeAreaView style={styles.container}>
      <Header title="Voice Mode" />
      <View style={styles.content}>
        <View style={styles.iconContainer}>
          <TouchableOpacity
            style={[styles.micButton, isRecording ? styles.micButtonActive : undefined]}
            onPress={onPressMic}
            disabled={isStreaming}
            activeOpacity={0.8}
          >
            <Ionicons name={isRecording ? 'stop' : 'mic'} size={56} color="#fff" />
          </TouchableOpacity>
        </View>
        <Text style={styles.title}>{isRecording ? 'Recording' : 'Voice Mode'}</Text>
        <Text style={styles.subtitle}>{statusText}</Text>
        {isStreaming && (
          <View style={{ marginTop: 16 }}>
            <ActivityIndicator size="small" color="#6366f1" />
        </View>
        )}
        <View style={styles.features}>
          <View style={styles.feature}>
            <Ionicons name="mic" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Tap to record, tap again to send</Text>
          </View>
          <View style={styles.feature}>
            <Ionicons name="cloud-upload" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Streams audio to server via WebSocket</Text>
          </View>
          <View style={styles.feature}>
            <Ionicons name="volume-high" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Plays AI voice response</Text>
          </View>
        </View>
      </View>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  content: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 32,
  },
  iconContainer: {
    marginBottom: 32,
  },
  micButton: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: '#6366f1',
    justifyContent: 'center',
    alignItems: 'center',
    shadowColor: '#000',
    shadowOpacity: 0.15,
    shadowOffset: { width: 0, height: 8 },
    shadowRadius: 12,
    elevation: 6,
  },
  micButtonActive: {
    backgroundColor: '#ef4444',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#333',
    textAlign: 'center',
    marginBottom: 16,
  },
  subtitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#6366f1',
    textAlign: 'center',
    marginBottom: 24,
  },
  description: {
    fontSize: 16,
    color: '#666',
    textAlign: 'center',
    lineHeight: 24,
    marginBottom: 48,
  },
  features: {
    width: '100%',
  },
  feature: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
    paddingHorizontal: 16,
  },
  featureText: {
    fontSize: 16,
    color: '#333',
    marginLeft: 12,
  },
});

export default VoiceScreen;

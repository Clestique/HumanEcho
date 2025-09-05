import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { View, Text, StyleSheet, SafeAreaView, TouchableOpacity, Platform, PermissionsAndroid, Linking, Animated, Easing, NativeModules } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import Header from '../components/Header';
import { VoiceScreenProps } from '../types';
import Voice from '@react-native-voice/voice';
import VoiceStreamClient from '../services/voiceStream';

const requestAndroidMicPermission = async () => {
  if (Platform.OS !== 'android') return true;
  try {
    const alreadyGranted = await PermissionsAndroid.check(PermissionsAndroid.PERMISSIONS.RECORD_AUDIO);
    if (alreadyGranted) return true;
    const granted = await PermissionsAndroid.request(PermissionsAndroid.PERMISSIONS.RECORD_AUDIO, {
      title: 'Microphone Permission',
      message: 'Clestique needs access to your microphone for voice transcription.',
      buttonNeutral: 'Ask Me Later',
      buttonNegative: 'Cancel',
      buttonPositive: 'OK',
    });
    if (granted === PermissionsAndroid.RESULTS.GRANTED) return true;
    if (granted === PermissionsAndroid.RESULTS.NEVER_ASK_AGAIN) {
      // Guide the user to settings
      try { Linking.openSettings(); } catch {}
    }
    return false;
  } catch {
    return false;
  }
};

const VoiceScreen: React.FC<VoiceScreenProps> = () => {
  const [isListening, setIsListening] = useState(false);
  const [partial, setPartial] = useState('');
  const [finalized, setFinalized] = useState<string[]>([]);
  const [permissionIssue, setPermissionIssue] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const wsRef = useRef<VoiceStreamClient | null>(null);
  const lastSentRef = useRef<number>(0);
  const pulse1 = useRef(new Animated.Value(0)).current;
  const pulse2 = useRef(new Animated.Value(0)).current;
  const isStartingRef = useRef<boolean>(false);

  const throttleMs = 200;

  const ensureVoiceLinked = useCallback(() => {
    const nativeVoice = (NativeModules as any)?.Voice;
    if (!nativeVoice) {
      setErrorMsg('Speech module not available. Use a Dev Build (expo run:android) instead of Expo Go, then reinstall.');
      return false;
    }
    return true;
  }, []);

  const sendPartialThrottled = useCallback((text: string) => {
    const now = Date.now();
    if (now - lastSentRef.current < throttleMs) return;
    lastSentRef.current = now;
    wsRef.current?.send({ type: 'partial', text });
  }, []);

  const startListening = useCallback(async () => {
    if (!ensureVoiceLinked()) return;
    // Check speech recognition availability first
    try {
      const available = await (Voice as any)?.isAvailable?.();
      if (available === false) {
        setErrorMsg('Speech recognition not available on this device.');
        return;
      }
      if (Platform.OS === 'android' && (Voice as any)?.getSpeechRecognitionServices) {
        try {
          const services = await (Voice as any)?.getSpeechRecognitionServices?.();
          if (!services || (Array.isArray(services) && services.length === 0)) {
            setErrorMsg('No speech service found. Install/enable Google Speech Services and try again.');
            return;
          }
        } catch {}
      }
    } catch {}

    const hasPermission = await requestAndroidMicPermission();
    if (!hasPermission) {
      setPermissionIssue('Microphone permission is required. Please enable it in Settings.');
      return;
    }
    setPermissionIssue(null);
    try {
      setPartial('');
      setErrorMsg(null);
      if (isStartingRef.current) return;
      isStartingRef.current = true;
      try { await (Voice as any)?.stop?.(); } catch {}
      try { await (Voice as any)?.cancel?.(); } catch {}
      await new Promise((r) => setTimeout(r, 150));
      await (Voice as any)?.start?.(Platform.select({ ios: 'en-US', android: 'en-US' }) || 'en-US', {
        EXTRA_PARTIAL_RESULTS: true,
      } as any);
      setIsListening(true);
      wsRef.current?.send({ type: 'start' });
      isStartingRef.current = false;
    } catch (e) {
      setIsListening(false);
      // Auto-retry once
      try {
        await new Promise((r) => setTimeout(r, 250));
        try { await (Voice as any)?.stop?.(); } catch {}
        try { await (Voice as any)?.cancel?.(); } catch {}
        await new Promise((r) => setTimeout(r, 150));
        await (Voice as any)?.start?.(Platform.select({ ios: 'en-US', android: 'en-US' }) || 'en-US', {
          EXTRA_PARTIAL_RESULTS: true,
        } as any);
        setIsListening(true);
        wsRef.current?.send({ type: 'start' });
        setErrorMsg(null);
      } catch (e2) {
        setErrorMsg('Could not start voice recognition. Please start again' + e2);
      } finally {
        isStartingRef.current = false;
      }
    }
  }, []);

  const stopListening = useCallback(async () => {
    try {
      await (Voice as any)?.stop?.();
    } catch {}
    setIsListening(false);
    wsRef.current?.send({ type: 'stop' });
  }, []);

  useEffect(() => {
    // Setup websocket connection once
    const client = new VoiceStreamClient('/v1/chat/stream');
    wsRef.current = client;
    client.connect();
    return () => {
      client.close();
      wsRef.current = null;
    };
  }, []);

  useEffect(() => {
    // Attach voice listeners
    if (!ensureVoiceLinked()) return;
    const voiceModule: any = Voice as any;
    if (!voiceModule) {
      setErrorMsg('Voice module not available. Rebuild the app with @react-native-voice/voice.');
      return;
    }
    voiceModule.onSpeechStart = () => {
      setIsListening(true);
      setErrorMsg(null);
    };
    voiceModule.onSpeechEnd = () => {
      setIsListening(false);
    };
    voiceModule.onSpeechError = (e: any) => {
      setIsListening(false);
      setErrorMsg(e?.error?.message || 'Speech recognition error');
    };
    voiceModule.onSpeechPartialResults = (e: any) => {
      const texts: string[] = e?.value || [];
      const latest = texts[0] || '';
      setPartial(latest);
      if (latest) sendPartialThrottled(latest);
    };
    voiceModule.onSpeechResults = (e: any) => {
      const texts: string[] = e?.value || [];
      const best = texts[0] || '';
      if (best) {
        setFinalized((prev) => [...prev, best]);
        setPartial('');
        wsRef.current?.send({ type: 'final', text: best });
      }
    };
    return () => {
      try { voiceModule?.destroy?.(); } catch {}
      try { voiceModule?.removeAllListeners?.(); } catch {}
    };
  }, [sendPartialThrottled]);

  useEffect(() => {
    // Pulse animation when listening
    if (isListening) {
      const makePulse = (val: Animated.Value, delay: number) =>
        Animated.loop(
          Animated.sequence([
            Animated.timing(val, { toValue: 1, duration: 1200, easing: Easing.out(Easing.quad), useNativeDriver: true, delay }),
            Animated.timing(val, { toValue: 0, duration: 0, useNativeDriver: true }),
          ])
        );
      const a1 = makePulse(pulse1, 0);
      const a2 = makePulse(pulse2, 600);
      a1.start();
      a2.start();
      return () => {
        a1.stop();
        a2.stop();
        pulse1.setValue(0);
        pulse2.setValue(0);
      };
    }
  }, [isListening, pulse1, pulse2]);

  const toggleListening = useCallback(() => {
    if (isListening) stopListening(); else startListening();
  }, [isListening, startListening, stopListening]);

  const transcript = useMemo(() => {
    const finalJoined = finalized.join(' ');
    return partial ? `${finalJoined} ${partial}`.trim() : finalJoined;
  }, [finalized, partial]);

  return (
    <SafeAreaView style={styles.container}>
      <Header title="Voice" />
      <View style={styles.content}>
        <View style={styles.iconContainer}>
          {isListening ? (
            <>
              <Animated.View
                style={[
                  styles.pulse,
                  {
                    transform: [{ scale: pulse1.interpolate({ inputRange: [0, 1], outputRange: [1, 1.8] }) }],
                    opacity: pulse1.interpolate({ inputRange: [0, 1], outputRange: [0.25, 0] }),
                  },
                ]}
              />
              <Animated.View
                style={[
                  styles.pulse,
                  {
                    transform: [{ scale: pulse2.interpolate({ inputRange: [0, 1], outputRange: [1, 2.2] }) }],
                    opacity: pulse2.interpolate({ inputRange: [0, 1], outputRange: [0.2, 0] }),
                  },
                ]}
              />
            </>
          ) : null}
          <TouchableOpacity onPress={toggleListening} activeOpacity={0.9} style={[styles.micButton, isListening && styles.micButtonActive]}>
            <Ionicons name={isListening ? 'mic' : 'mic-outline'} size={56} color="#fff" />
          </TouchableOpacity>
        </View>
        <Text style={styles.title}>{isListening ? 'Listening…' : 'Tap to Speak'}</Text>
        <Text style={styles.subtitle}>Realtime on-device transcription, streaming text to server</Text>
        <View style={styles.features}>
          <View style={styles.feature}>
            <Ionicons name="lock-closed" size={22} color="#6366f1" />
            <Text style={styles.featureText}>Partial results streamed as you speak</Text>
          </View>
          <View style={styles.feature}>
            <Ionicons name="hardware-chip" size={22} color="#6366f1" />
            <Text style={styles.featureText}>Finalized segments sent on pause</Text>
          </View>
        </View>
        <View style={styles.transcriptBox}>
          <Text style={styles.transcriptText}>
            {transcript || 'Say something…'}
          </Text>
        </View>
        {permissionIssue ? (
          <View style={styles.permissionBox}>
            <Text style={styles.permissionText}>{permissionIssue}</Text>
          </View>
        ) : null}
        {errorMsg ? (
          <View style={styles.permissionBox}>
            <Text style={styles.permissionText}>{errorMsg}</Text>
          </View>
        ) : null}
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
  pulse: {
    position: 'absolute',
    width: 160,
    height: 160,
    borderRadius: 80,
    backgroundColor: '#6366f1',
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
    backgroundColor: '#4f46e5',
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
  transcriptBox: {
    marginTop: 16,
    width: '100%',
    paddingHorizontal: 16,
  },
  transcriptText: {
    fontSize: 18,
    color: '#111',
  },
  permissionBox: {
    marginTop: 12,
    paddingHorizontal: 16,
  },
  permissionText: {
    fontSize: 14,
    color: '#dc2626',
  },
});

export default VoiceScreen;

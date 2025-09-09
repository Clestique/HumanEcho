import React, { useCallback, useEffect, useRef, useState } from 'react';
import { View, Text, StyleSheet, SafeAreaView, Platform, Alert, PermissionsAndroid, TouchableOpacity, Animated, Easing, NativeModules } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import Header from '../components/Header';
import { VoiceScreenProps } from '../types';
import Voice from '@react-native-voice/voice';

const requestAppPermissions = async () => {
  if (Platform.OS === 'android') {
    // 1) Microphone first
    let micGranted = await PermissionsAndroid.check(PermissionsAndroid.PERMISSIONS.RECORD_AUDIO);
    if (!micGranted) {
      const micRes = await PermissionsAndroid.request(PermissionsAndroid.PERMISSIONS.RECORD_AUDIO);
      micGranted = micRes === PermissionsAndroid.RESULTS.GRANTED;
    }

    // 2) Notifications on Android 13+
    let notifGranted = await PermissionsAndroid.check(PermissionsAndroid.PERMISSIONS.POST_NOTIFICATIONS);
      if (!notifGranted) {
        const notifRes = await PermissionsAndroid.request(PermissionsAndroid.PERMISSIONS.POST_NOTIFICATIONS);
        notifGranted = notifRes === PermissionsAndroid.RESULTS.GRANTED;
    }

    return { micGranted, notifGranted };
  }
  return { micGranted: true, notifGranted: true };
}

const VoiceScreen: React.FC<VoiceScreenProps> = () => {
  const [isListening, setIsListening] = useState<boolean>(false);
  const [transcript, setTranscript] = useState<string>('');

  const scaleAnim = useRef(new Animated.Value(0)).current;
  const opacityAnim = useRef(new Animated.Value(0)).current;
  const pulseAnimRef = useRef<Animated.CompositeAnimation | null>(null);

  const startPulse = useCallback(() => {
    opacityAnim.setValue(0.25);
    scaleAnim.setValue(1);
    const loop = Animated.loop(
      Animated.sequence([
        Animated.timing(scaleAnim, { toValue: 1.4, duration: 900, easing: Easing.out(Easing.quad), useNativeDriver: true }),
        Animated.timing(opacityAnim, { toValue: 0, duration: 900, useNativeDriver: true }),
        Animated.timing(scaleAnim, { toValue: 1, duration: 0, useNativeDriver: true }),
        Animated.timing(opacityAnim, { toValue: 0.25, duration: 0, useNativeDriver: true }),
      ])
    );
    pulseAnimRef.current = loop;
    loop.start();
  }, [opacityAnim, scaleAnim]);

  const stopPulse = useCallback(() => {
    pulseAnimRef.current?.stop();
    opacityAnim.setValue(0);
    scaleAnim.setValue(1);
  }, [opacityAnim, scaleAnim]);

  useEffect(() => {
    (async () => {
      try {
        const res = await requestAppPermissions();
        if (!res.micGranted) {
          Alert.alert('Microphone required', 'Please allow microphone access in Settings to use voice input.');
        }
        if (!res.notifGranted) {
          Alert.alert('Notifications required', 'Please allow notifications access in Settings to use voice input.');
        }
        console.log('NativeModules.Voice:', require('react-native').NativeModules.Voice)
      } catch {}
    })();
  }, []);

  useEffect(() => {
    const nativeVoice = (NativeModules as any)?.Voice;
    if (!nativeVoice) return;

    const onSpeechStart = () => { setIsListening(true); startPulse(); };
    const onSpeechEnd = () => { setIsListening(false); stopPulse(); };
    const onSpeechResults = (event: any) => {
      const value: string | undefined = event?.value?.[0];
      if (typeof value === 'string') {
        setTranscript(value);
        // eslint-disable-next-line no-console
        console.log('Recognized:', value);
      }
    };
    const onSpeechError = () => { setIsListening(false); stopPulse(); };

    Voice.onSpeechStart = onSpeechStart;
    Voice.onSpeechEnd = onSpeechEnd;
    Voice.onSpeechResults = onSpeechResults;
    Voice.onSpeechError = onSpeechError;

    return () => {
      try { Voice.destroy().catch(() => {}); } catch {}
      try { Voice.removeAllListeners(); } catch {}
    };
  }, [startPulse, stopPulse]);

  const ensureMicPermission = useCallback(async () => {
    if (Platform.OS !== 'android') return true;
    let micGranted = await PermissionsAndroid.check(PermissionsAndroid.PERMISSIONS.RECORD_AUDIO);
    if (!micGranted) {
      const micRes = await PermissionsAndroid.request(PermissionsAndroid.PERMISSIONS.RECORD_AUDIO);
      micGranted = micRes === PermissionsAndroid.RESULTS.GRANTED;
    }
    return micGranted;
  }, []);

  const toggleListening = useCallback(async () => {
    const micOk = await ensureMicPermission();
    if (!micOk) return;
    const nativeVoice = (NativeModules as any)?.Voice;
    if (!nativeVoice) {
      Alert.alert('Voice not available', 'Rebuild the app so @react-native-voice/voice native module is linked.');
      return;
    }
    try {
      if (isListening) {
        await Voice.stop();
        setIsListening(false);
        stopPulse();
      } else {
        setTranscript('');
        await Voice.start(Platform.select({ ios: 'en-US', android: 'en-US' }) || 'en-US');
      }
    } catch (e) {
      // eslint-disable-next-line no-console
      console.warn('Voice toggle failed:', e);
      setIsListening(false);
      stopPulse();
    }
  }, [ensureMicPermission, isListening, stopPulse]);

  return (
    <SafeAreaView style={styles.container}>
      <Header title="Voice" />
      <View style={styles.content}>
        <View style={styles.iconContainer}>
          <Animated.View style={[styles.pulse, { opacity: opacityAnim, transform: [{ scale: scaleAnim }] }]} />
          <TouchableOpacity activeOpacity={0.8} style={[styles.micButton, isListening && styles.micButtonActive]} onPress={toggleListening}>
            <Ionicons name={isListening ? 'mic' : 'mic-outline'} size={48} color="#fff" />
          </TouchableOpacity>
        </View>
        <Text style={styles.title}>{isListening ? 'Listening…' : 'Tap to Speak'}</Text>
        <Text style={styles.transcript}>{transcript || ' '}</Text>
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
    marginBottom: 24,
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
    fontSize: 20,
    fontWeight: '600',
    color: '#333',
    textAlign: 'center',
    marginTop: 12,
  },
  transcript: {
    marginTop: 8,
    fontSize: 16,
    color: '#111',
    textAlign: 'center',
    paddingHorizontal: 24,
  },
});

export default VoiceScreen;

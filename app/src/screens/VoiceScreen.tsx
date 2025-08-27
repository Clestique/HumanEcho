import React from 'react';
import { View, Text, StyleSheet, SafeAreaView } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import Header from '../components/Header';
import { VoiceScreenProps } from '../types';

const VoiceScreen: React.FC<VoiceScreenProps> = () => {
  return (
    <SafeAreaView style={styles.container}>
      <Header title="Voice" />
      <View style={styles.content}>
        <View style={styles.iconContainer}>
          <View style={styles.micButton}>
            <Ionicons name="mic" size={56} color="#fff" />
          </View>
        </View>
        <Text style={styles.title}>Coming Soon</Text>
        <Text style={styles.subtitle}>On-device processing for privacy</Text>
        <View style={styles.features}>
          <View style={styles.feature}>
            <Ionicons name="lock-closed" size={22} color="#6366f1" />
            <Text style={styles.featureText}>No cloud audio uploads</Text>
          </View>
          <View style={styles.feature}>
            <Ionicons name="hardware-chip" size={22} color="#6366f1" />
            <Text style={styles.featureText}>Optimized on-device speech recognition</Text>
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
});

export default VoiceScreen;

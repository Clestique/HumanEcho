import React from 'react';
import { View, Text, StyleSheet, SafeAreaView } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import Header from '../components/Header';
import { VoiceScreenProps } from '../types';

const VoiceScreen: React.FC<VoiceScreenProps> = ({ navigation }) => {
  return (
    <SafeAreaView style={styles.container}>
      <Header title="Voice Mode" />
      
      <View style={styles.content}>
        <View style={styles.iconContainer}>
          <Ionicons name="mic" size={80} color="#6366f1" />
        </View>
        
        <Text style={styles.title}>Voice Mode</Text>
        
        <Text style={styles.subtitle}>
          Coming Soon!
        </Text>
        
        <Text style={styles.description}>
          We're working hard to bring you voice interaction capabilities. 
          Soon you'll be able to have natural conversations with Clestique using your voice.
        </Text>
        
        <View style={styles.features}>
          <View style={styles.feature}>
            <Ionicons name="mic" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Voice-to-Text Conversion</Text>
          </View>
          
          <View style={styles.feature}>
            <Ionicons name="volume-high" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Text-to-Speech Response</Text>
          </View>
          
          <View style={styles.feature}>
            <Ionicons name="ear" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Natural Language Processing</Text>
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

import React from 'react';
import { View, Text, StyleSheet, SafeAreaView, ScrollView } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import Header from '../components/Header';
import { MindfulnessScreenProps } from '../types';

const MindfulnessScreen: React.FC<MindfulnessScreenProps> = ({ navigation }) => {
  return (
    <SafeAreaView style={styles.container}>
      <Header title="Mindfulness" />
      
      <ScrollView style={styles.scrollView} contentContainerStyle={styles.content}>
        <View style={styles.iconContainer}>
          <Ionicons name="leaf" size={80} color="#6366f1" />
        </View>
        
        <Text style={styles.title}>Mindfulness</Text>
        
        <Text style={styles.subtitle}>
          Coming Soon!
        </Text>
        
        <Text style={styles.description}>
          Discover inner peace and mental clarity with our upcoming mindfulness features. 
          We're developing tools to help you stay present and mindful in your daily life.
        </Text>
        
        <View style={styles.features}>
          <View style={styles.feature}>
            <Ionicons name="timer" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Guided Meditation Sessions</Text>
          </View>
          
          <View style={styles.feature}>
            <Ionicons name="heart" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Breathing Exercises</Text>
          </View>
          
          <View style={styles.feature}>
            <Ionicons name="journal" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Mindfulness Journaling</Text>
          </View>
          
          <View style={styles.feature}>
            <Ionicons name="trending-up" size={24} color="#6366f1" />
            <Text style={styles.featureText}>Progress Tracking</Text>
          </View>
        </View>
        
        <View style={styles.quoteContainer}>
          <Text style={styles.quote}>
            "Mindfulness is the practice of purposely focusing your attention on the present moment—and accepting it without judgment."
          </Text>
          <Text style={styles.quoteAuthor}>— Jon Kabat-Zinn</Text>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  scrollView: {
    flex: 1,
  },
  content: {
    flexGrow: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 32,
    paddingVertical: 20,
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
    marginBottom: 48,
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
  quoteContainer: {
    backgroundColor: '#f8f9fa',
    padding: 24,
    borderRadius: 12,
    borderLeftWidth: 4,
    borderLeftColor: '#6366f1',
    width: '100%',
  },
  quote: {
    fontSize: 16,
    color: '#333',
    fontStyle: 'italic',
    lineHeight: 24,
    marginBottom: 12,
  },
  quoteAuthor: {
    fontSize: 14,
    color: '#666',
    textAlign: 'right',
  },
});

export default MindfulnessScreen;

import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

interface HeaderProps {
  title?: string;
  onNotificationPress?: () => void;
}

const Header: React.FC<HeaderProps> = ({ title, onNotificationPress }) => {
  try {
    return (
      <View style={styles.header}>
        <View style={styles.logoContainer}>
          <Text style={styles.logo}>Clestique</Text>
        </View>
        
        {title && (
          <Text style={styles.title}>{String(title)}</Text>
        )}
        
        <TouchableOpacity 
          style={styles.notificationButton}
          onPress={onNotificationPress}
        >
          <Ionicons name="notifications-outline" size={24} color="#333" />
        </TouchableOpacity>
      </View>
    );
  } catch (error) {
    return (
      <View style={styles.header}>
        <Text style={styles.logo}>Clestique</Text>
      </View>
    );
  }
};

const styles = StyleSheet.create({
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
    paddingTop: 50, // Account for status bar
  },
  logoContainer: {
    flex: 1,
  },
  logo: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#6366f1',
  },
  title: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
    flex: 1,
    textAlign: 'center',
  },
  notificationButton: {
    padding: 8,
  },
});

export default Header;

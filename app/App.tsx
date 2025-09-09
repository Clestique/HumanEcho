import React, { useEffect } from 'react';
import { StatusBar } from 'expo-status-bar';
import AppNavigator from './src/navigation/AppNavigator';
import { UserProvider } from './src/context/UserContext';
import Purchases from 'react-native-purchases';

export default function App() {
  useEffect(() => {
    try {
      const apiKey = process.env.EXPO_PUBLIC_REVENUECAT_API_KEY || 'goog_wBckSRPKKUlYSPDWlxyqCqbkYou';
      Purchases.setLogLevel(Purchases.LOG_LEVEL.DEBUG);
      Purchases.configure({
        apiKey: apiKey,
        appUserID: "123",
      });
    } catch (e) {
      console.warn('Failed to configure RevenueCat Purchases', e);
    }
  }, []);

  return (
    <UserProvider>
      <StatusBar style="auto" />
      <AppNavigator />
    </UserProvider>
  );
}

import React, { useContext, useEffect, useState } from 'react';
import { View, Text, StyleSheet, SafeAreaView, TouchableOpacity, Alert, Pressable, FlatList } from 'react-native';
import Header from '../components/Header';
import { VoiceScreenProps } from '../types';
import RevenueCatUI, { PAYWALL_RESULT } from 'react-native-purchases-ui';
import { useUser } from '../context/UserContext';
import {PurchasesPackage} from 'react-native-purchases';
import Purchases from 'react-native-purchases';
import PackageItem from '../components/PackageItem';


const VoiceScreen: React.FC<VoiceScreenProps> = () => {
  const [packages, setPackages] = useState<PurchasesPackage[]>([]);
  useEffect(() => {
    // Get current available packages
    const getPackages = async () => {
      try {
        const offerings = await Purchases.getOfferings();
        if (offerings.current !== null && offerings.current.availablePackages.length !== 0) {
          setPackages(offerings.current.availablePackages);
        }
      } catch (e: any) {
        Alert.alert('Error getting offers', e.message);
      }
    };

    getPackages();
  }, []);
  const header = () => <Text style={styles.text}>Magic Weather Premium</Text>;
  const footer = () => {
    console.warn(
      "Modify this value to reflect your app's Privacy Policy and Terms & Conditions agreements. Required to make it through App Review.",
    );
    return <Text style={styles.text}>Magic Weather Premium</Text>;
  };
  const { updateUserProfile } = useUser();
  const [isPurchasing, setIsPurchasing] = useState(false);

  const onUpgradePress = async () => {
    try {
      const result = await RevenueCatUI.presentPaywall();
      if (result === PAYWALL_RESULT.PURCHASED || result === PAYWALL_RESULT.RESTORED) {
        updateUserProfile({ isPremium: true });
      }
    } catch (e) {
      Alert.alert('Paywall unavailable', 'Please check your internet connection and ensure the app is configured with a RevenueCat Public SDK key.');
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <Header title="Voice" />
      <View style={styles.content}>
        <Text style={styles.title}>Coming soon</Text>
        <Text style={styles.subtitle}>Voice features are on the way. Upgrade to support development and get premium access when it launches.</Text>
        <TouchableOpacity style={styles.upgradeButton} activeOpacity={0.9} onPress={onUpgradePress}>
          <Text style={styles.upgradeText}>Upgrade to Premium</Text>
        </TouchableOpacity>
      </View>
      <View style={styles.page}>
      <FlatList
        data={packages}
        renderItem={({item}) => <PackageItem purchasePackage={item} setIsPurchasing={setIsPurchasing} />}
        keyExtractor={item => item.identifier}
        ListHeaderComponent={header}
        ListHeaderComponentStyle={styles.headerFooterContainer}
        ListFooterComponent={footer}
        ListFooterComponentStyle={styles.headerFooterContainer}
      />

      {isPurchasing && <View style={styles.overlay} />}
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
  title: {
    fontSize: 20,
    fontWeight: '600',
    color: '#333',
    textAlign: 'center',
    marginTop: 12,
  },
  subtitle: {
    marginTop: 8,
    fontSize: 16,
    color: '#555',
    textAlign: 'center',
    paddingHorizontal: 24,
  },
  upgradeButton: {
    marginTop: 24,
    backgroundColor: '#6366f1',
    paddingHorizontal: 24,
    paddingVertical: 14,
    borderRadius: 10,
    shadowColor: '#000',
    shadowOpacity: 0.15,
    shadowOffset: { width: 0, height: 8 },
    shadowRadius: 12,
    elevation: 6,
  },
  upgradeText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  page: {
    padding: 16,
    display: 'flex',
    flexDirection: 'column',
  },
  text: {
    color: 'lightgrey',
  },
  headerFooterContainer: {
    marginVertical: 32,
  },
  overlay: {
    flex: 1,
    position: 'absolute',
    left: 0,
    top: 0,
    right: 0,
    bottom: 0,
    opacity: 0.5,
    backgroundColor: 'black',
    zIndex: 1000,
  },
  closeButton: {
    position: 'absolute',
    top: 16,
    right: 16,
    zIndex: 100,
    backgroundColor: 'black',
    padding: 8,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#808080',
  },
  closeButtonText: {
    color: 'white',
  }
});

export default VoiceScreen;

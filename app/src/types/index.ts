import { StackNavigationProp } from '@react-navigation/stack';
import { BottomTabNavigationProp } from '@react-navigation/bottom-tabs';

export interface ChatMessage {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
  responseTime?: number;
  uiProcessingTime?: number;
}

export interface UserProfile {
  id: string;
  name: string;
  email?: string;
  avatar?: string;
  sessionId?: string;
  isPremium?: boolean;
}

// Navigation types
export type RootStackParamList = {
  Onboarding: undefined;
  Main: undefined;
};

export type MainTabParamList = {
  Chat: undefined;
  Voice: undefined;
  Profile: undefined;
  Mindfulness: undefined;
};

export type RootStackNavigationProp = StackNavigationProp<RootStackParamList>;
export type MainTabNavigationProp = BottomTabNavigationProp<MainTabParamList>;

export interface OnboardingScreenProps {
  navigation: RootStackNavigationProp;
}

export interface ChatScreenProps {
  navigation: MainTabNavigationProp;
}

export interface VoiceScreenProps {
  navigation: MainTabNavigationProp;
}

export interface ProfileScreenProps {
  navigation: MainTabNavigationProp;
}

export interface MindfulnessScreenProps {
  navigation: MainTabNavigationProp;
}

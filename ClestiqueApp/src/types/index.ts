export interface ChatMessage {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
}

export interface UserProfile {
  id: string;
  name: string;
  email?: string;
  avatar?: string;
}

export interface RootStackParamList {
  Onboarding: undefined;
  Main: undefined;
}

export interface MainTabParamList {
  Chat: undefined;
  Voice: undefined;
  Profile: undefined;
  Mindfulness: undefined;
}

export interface OnboardingScreenProps {
  navigation: any;
}

export interface ChatScreenProps {
  navigation: any;
}

export interface VoiceScreenProps {
  navigation: any;
}

export interface ProfileScreenProps {
  navigation: any;
}

export interface MindfulnessScreenProps {
  navigation: any;
}

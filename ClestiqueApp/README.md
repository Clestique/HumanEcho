# Clestique Mobile App

A React Native mobile application for Clestique, an AI companion app with chat, voice, and mindfulness features.

## Features

- **Chat Interface**: ChatGPT-like chat interface for AI conversations
- **Voice Mode**: Coming soon - Voice interaction capabilities
- **Profile Management**: View and update user profile information
- **Mindfulness**: Coming soon - Mindfulness and meditation features
- **Cross-platform**: Works on both iOS and Android

## Tech Stack

- **React Native** with Expo
- **TypeScript** for type safety
- **React Navigation** for navigation
- **Expo Vector Icons** for icons
- **Custom API Service** for backend communication

## Project Structure

```
src/
├── components/          # Reusable UI components
│   └── Header.tsx      # App header with logo and notifications
├── navigation/          # Navigation configuration
│   └── AppNavigator.tsx # Main navigation setup
├── screens/            # Screen components
│   ├── OnboardingScreen.tsx
│   ├── ChatScreen.tsx
│   ├── VoiceScreen.tsx
│   ├── ProfileScreen.tsx
│   └── MindfulnessScreen.tsx
├── services/           # API and external services
│   └── api.ts         # Backend API communication
└── types/             # TypeScript type definitions
    └── index.ts       # App-wide type definitions
```

## Getting Started

### Prerequisites

- Node.js (v16 or higher)
- npm or yarn
- Expo CLI
- iOS Simulator (for iOS development)
- Android Studio (for Android development)

### Installation

1. **Clone the repository**
   ```bash
   cd ClestiqueApp
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm start
   ```

4. **Run on device/simulator**
   ```bash
   # For iOS
   npm run ios
   
   # For Android
   npm run android
   
   # For web (development)
   npm run web
   ```

## Configuration

### Backend API

Update the API base URL in `src/services/api.ts`:

```typescript
const API_BASE_URL = 'http://your-backend-url:8000';
```

### Environment Variables

Create a `.env` file in the root directory for environment-specific configuration:

```env
API_BASE_URL=http://localhost:8000
```

## App Flow

1. **Onboarding**: Welcome screen with app introduction
2. **Main App**: Tab-based navigation with 4 main sections:
   - **Chat**: AI conversation interface
   - **Voice**: Voice interaction (coming soon)
   - **Profile**: User profile management
   - **Mindfulness**: Mindfulness features (coming soon)

## Navigation Structure

- **Stack Navigation**: Onboarding → Main App
- **Tab Navigation**: Chat | Voice | Profile | Mindfulness

## API Integration

The app includes a comprehensive API service for:
- Chat message sending/receiving
- Session management
- User profile operations
- Chat history retrieval

## Development

### Adding New Screens

1. Create a new screen component in `src/screens/`
2. Add the screen to the navigation in `src/navigation/AppNavigator.tsx`
3. Update types in `src/types/index.ts`

### Styling

The app uses React Native StyleSheet for styling with a consistent color scheme:
- Primary: `#6366f1` (Indigo)
- Background: `#f8f9fa` (Light Gray)
- Text: `#333` (Dark Gray)
- Secondary Text: `#666` (Medium Gray)

### Icons

The app uses Expo Vector Icons (Ionicons) for all icons. To add new icons:

```typescript
import { Ionicons } from '@expo/vector-icons';
<Ionicons name="icon-name" size={24} color="#6366f1" />
```

## Building for Production

### Android

```bash
expo build:android
```

### iOS

```bash
expo build:ios
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please contact the development team or create an issue in the repository.

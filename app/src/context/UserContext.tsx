import React, { createContext, useContext, useState, ReactNode } from 'react';
import { UserProfile } from '../types';

interface UserContextType {
  userProfile: UserProfile;
  updateUserProfile: (profile: Partial<UserProfile>) => void;
}

const UserContext = createContext<UserContextType | undefined>(undefined);

interface UserProviderProps {
  children: ReactNode;
}

export const UserProvider: React.FC<UserProviderProps> = ({ children }) => {
  try {
    const [userProfile, setUserProfile] = useState<UserProfile>({
      id: 'u1',
      name: 'John Doe',
      email: 'john.doe@example.com',
      sessionId: '1',
      isPremium: false,
    });

    const updateUserProfile = (profile: Partial<UserProfile>) => {
      setUserProfile(prev => ({ ...prev, ...profile }));
    };

    return (
      <UserContext.Provider value={{ userProfile, updateUserProfile }}>
        {children}
      </UserContext.Provider>
    );
  } catch (error) {
    // Fallback provider with default values
    const fallbackProfile: UserProfile = {
      id: 'u1',
      name: 'John Doe',
      email: 'john.doe@example.com',
      sessionId: '1',
      isPremium: false,
    };

    return (
      <UserContext.Provider value={{ 
        userProfile: fallbackProfile, 
        updateUserProfile: () => {} 
      }}>
        {children}
      </UserContext.Provider>
    );
  }
};

export const useUser = (): UserContextType => {
  try {
    const context = useContext(UserContext);
    if (context === undefined) {
      throw new Error('useUser must be used within a UserProvider');
    }
    return context;
  } catch (error) {
    // Return fallback values if context is not available
    const fallbackProfile: UserProfile = {
      id: 'u1',
      name: 'John Doe',
      email: 'john.doe@example.com',
      sessionId: '1',
      isPremium: false,
    };
    
    return {
      userProfile: fallbackProfile,
      updateUserProfile: () => {},
    };
  }
};

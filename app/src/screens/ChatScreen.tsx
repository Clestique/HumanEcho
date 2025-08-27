import React, { useState, useRef, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TextInput,
  TouchableOpacity,
  FlatList,
  KeyboardAvoidingView,
  Platform,
  SafeAreaView,
  Alert,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import Header from '../components/Header';
import { ChatScreenProps, ChatMessage } from '../types';
import apiService from '../services/api';
import { useUser } from '../context/UserContext';

const ChatScreen: React.FC<ChatScreenProps> = ({ navigation }) => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: '1',
      text: 'Hello! I\'m Clestique, your AI companion. How can I help you today?',
      isUser: false,
      timestamp: new Date(),
      responseTime: undefined,
      uiProcessingTime: undefined,
    },
  ]);
  const [inputText, setInputText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { userProfile } = useUser();
  const flatListRef = useRef<FlatList>(null);
  const [inputBarHeight, setInputBarHeight] = useState<number>(60);

  const sendMessage = async () => {
    if (!inputText.trim() || isLoading) return;

    // UI Processing Start
    const uiStartTime = Date.now();
    
    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      text: inputText.trim(),
      isUser: true,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsLoading(true);

    const uiProcessingTime = Date.now() - uiStartTime;
    const networkStartTime = Date.now();

    try {
      const response = await apiService.sendMessage({
        user_id: userProfile.id,
        session_id: userProfile.sessionId || '',
        message: userMessage.text,
      });

      const networkTime = Date.now() - networkStartTime;
      const responseProcessingStart = Date.now();

      const rawText = response?.assistant_json?.text as any;
      const safeText = typeof rawText === 'string'
        ? rawText
        : rawText == null
          ? ''
          : Array.isArray(rawText)
            ? rawText.join(' ')
            : typeof rawText === 'object'
              ? JSON.stringify(rawText)
              : String(rawText);

      const aiMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        text: safeText,
        isUser: false,
        timestamp: new Date(),
        responseTime: networkTime,
        uiProcessingTime: uiProcessingTime,
      };
      
      setMessages(prev => [...prev, aiMessage]);
      
      const responseProcessingTime = Date.now() - responseProcessingStart;
      const totalTime = Date.now() - uiStartTime;
      
    } catch (error) {
      const networkTime = Date.now() - networkStartTime;
      const responseProcessingStart = Date.now();
      
      // Safely handle error message
      let errorText = 'Sorry, I encountered an error. Please try again later.';
      if (error instanceof Error) {
        errorText = error.message || errorText;
      }
      
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        text: errorText,
        isUser: false,
        timestamp: new Date(),
        responseTime: networkTime,
        uiProcessingTime: uiProcessingTime,
      };
      
      setMessages(prev => [...prev, errorMessage]);
      
      const responseProcessingTime = Date.now() - responseProcessingStart;
      const totalTime = Date.now() - uiStartTime;
      
      Alert.alert(
        'Connection Error',
        'Unable to connect to the server. Please check your internet connection and try again.',
        [{ text: 'OK' }]
      );
    } finally {
      setIsLoading(false);
    }
  };

  const renderMessage = ({ item }: { item: ChatMessage }) => {
    try {
      return (
        <View style={[styles.messageContainer, item.isUser ? styles.userMessage : styles.aiMessage]}>
          <View style={[styles.messageBubble, item.isUser ? styles.userBubble : styles.aiBubble]}>
            <Text style={[styles.messageText, item.isUser ? styles.userText : styles.aiText]}>
              {typeof item.text === 'string' ? item.text : String(item.text ?? '') || 'No message content'}
            </Text>
            <View style={styles.messageFooter}>
              <Text style={styles.timestamp}>
                {item.timestamp ? String(item.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })) : '--:--'}
              </Text>
              {item.responseTime ? (
                <View style={styles.latencyInfo}>
                  <Text style={[
                    styles.responseTime,
                    item.responseTime > 2000 && styles.highLatency
                  ]}>
                    {item.responseTime}ms
                  </Text>
                  {item.uiProcessingTime ? (
                    <Text style={styles.uiTime}>
                      UI: {item.uiProcessingTime}ms
                    </Text>
                  ) : null}
                </View>
              ) : null}
            </View>
          </View>
        </View>
      );
    } catch (error) {
      return (
        <View style={[styles.messageContainer, styles.aiMessage]}>
          <View style={[styles.messageBubble, styles.aiBubble]}>
            <Text style={styles.messageText}>Error rendering message</Text>
          </View>
        </View>
      );
    }
  };

  const renderLoadingIndicator = () => {
    if (!isLoading) return null;
    
    try {
      return (
        <View style={[styles.messageContainer, styles.aiMessage]}>
          <View style={[styles.messageBubble, styles.aiBubble]}>
            <View style={styles.typingIndicator}>
              <View style={styles.dot} />
              <View style={styles.dot} />
              <View style={styles.dot} />
            </View>
            <Text style={styles.loadingText}>{'AI is thinking...'}</Text>
          </View>
        </View>
      );
    } catch (error) {
      return null;
    }
  };

  const handleListContentSizeChange = () => {
    flatListRef.current?.scrollToEnd({ animated: true });
  };

  const handleNotificationPress = () => {
    Alert.alert('Notifications', 'Notification feature coming soon!');
  };

  return (
    <SafeAreaView style={styles.container}>
      <Header title="Chat" onNotificationPress={handleNotificationPress} />
      
      <KeyboardAvoidingView 
        style={styles.keyboardAvoidingView}
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        keyboardVerticalOffset={Platform.OS === 'ios' ? 90 : 0}
      >
        <FlatList
          ref={flatListRef}
          data={messages}
          renderItem={renderMessage}
          keyExtractor={(item) => item.id.toString()}
          style={styles.messagesList}
          contentContainerStyle={[styles.messagesContent, { paddingBottom: inputBarHeight + 8 }]}
          keyboardShouldPersistTaps="handled"
          onContentSizeChange={handleListContentSizeChange}
          initialNumToRender={12}
          windowSize={10}
          removeClippedSubviews={true}
          ListFooterComponent={renderLoadingIndicator}
          ListEmptyComponent={() => {
            try {
              return (
                <View style={styles.emptyContainer}>
                  <Text style={styles.emptyText}>No messages yet</Text>
                </View>
              );
            } catch (error) {
              return null;
            }
          }}
          showsVerticalScrollIndicator={false}
        />
        
        <View
          style={styles.inputContainer}
          onLayout={(e) => {
            const { height } = e.nativeEvent.layout;
            if (height && Math.abs(height - inputBarHeight) > 1) {
              setInputBarHeight(height);
            }
          }}
        >
          <TextInput
            style={styles.textInput}
            value={inputText}
            onChangeText={setInputText}
            placeholder="Type your message..."
            placeholderTextColor="#999"
            multiline
            maxLength={1000}
            editable={true}
            autoFocus={false}
          />
          <TouchableOpacity
            style={[styles.sendButton, (!inputText.trim() || isLoading) && styles.sendButtonDisabled]}
            onPress={sendMessage}
            disabled={!inputText.trim() || isLoading}
            activeOpacity={0.7}
          >
            <Ionicons 
              name="send" 
              size={20} 
              color={(!inputText.trim() || isLoading) ? '#ccc' : '#fff'} 
            />
          </TouchableOpacity>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8f9fa',
  },
  keyboardAvoidingView: {
    flex: 1,
  },
  messagesList: {
    flex: 1,
  },
  messagesContent: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    flexGrow: 1,
  },
  messageContainer: {
    marginVertical: 4,
  },
  userMessage: {
    alignItems: 'flex-end',
  },
  aiMessage: {
    alignItems: 'flex-start',
  },
  messageBubble: {
    maxWidth: '80%',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 20,
  },
  userBubble: {
    backgroundColor: '#6366f1',
  },
  aiBubble: {
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#e5e7eb',
  },
  messageText: {
    fontSize: 16,
    lineHeight: 22,
  },
  userText: {
    color: '#fff',
  },
  aiText: {
    color: '#333',
  },
  messageFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: 4,
  },
  timestamp: {
    fontSize: 12,
    color: '#999',
  },
  latencyInfo: {
    alignItems: 'flex-end',
  },
  responseTime: {
    fontSize: 10,
    color: '#999',
    fontStyle: 'italic',
  },
  uiTime: {
    fontSize: 8,
    color: '#ccc',
    fontStyle: 'italic',
  },
  highLatency: {
    color: '#ff4444',
    fontWeight: 'bold',
  },
  typingIndicator: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  dot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: '#999',
    marginHorizontal: 2,
    opacity: 0.6,
  },
  loadingText: {
    fontSize: 14,
    color: '#666',
    fontStyle: 'italic',
  },
  inputContainer: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: '#fff',
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  textInput: {
    flex: 1,
    borderWidth: 1,
    borderColor: '#e5e7eb',
    borderRadius: 20,
    paddingHorizontal: 16,
    paddingVertical: 12,
    marginRight: 8,
    maxHeight: 100,
    fontSize: 16,
    backgroundColor: '#fff',
  },
  sendButton: {
    backgroundColor: '#6366f1',
    width: 40,
    height: 40,
    borderRadius: 20,
    alignItems: 'center',
    justifyContent: 'center',
  },
  sendButtonDisabled: {
    backgroundColor: '#e5e7eb',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 20,
  },
  emptyText: {
    fontSize: 18,
    color: '#999',
    fontStyle: 'italic',
  },
});

export default ChatScreen;

import React, { useState, useEffect, useRef } from 'react';
import { Box, Button, Heading, Text, Select, Flex, Switch, FormControl, FormLabel, useToast } from '@chakra-ui/react';
import { FaMicrophone, FaMicrophoneSlash } from 'react-icons/fa';
import { useWebSpeech } from '../hooks/useWebSpeech';

const SpeechRecognitionComponent = ({ onTranscriptUpdate }) => {
  const toast = useToast();
  const {
    isListening,
    transcript,
    confidence,
    startListening,
    stopListening,
    availableVoices,
    selectedVoice,
    setSelectedVoice,
    supportsSpeechRecognition,
  } = useWebSpeech();

  const [language, setLanguage] = useState('en-US');
  const [continuous, setContinuous] = useState(true);
  const [interimResults, setInterimResults] = useState(true);
  const [maxAlternatives, setMaxAlternatives] = useState(1);
  
  // Available languages for speech recognition
  const availableLanguages = [
    { value: 'en-US', label: 'English (US)' },
    { value: 'en-GB', label: 'English (UK)' },
    { value: 'es-ES', label: 'Spanish' },
    { value: 'fr-FR', label: 'French' },
    { value: 'de-DE', label: 'German' },
    { value: 'it-IT', label: 'Italian' },
    { value: 'ja-JP', label: 'Japanese' },
    { value: 'ko-KR', label: 'Korean' },
    { value: 'zh-CN', label: 'Chinese (Simplified)' },
    { value: 'zh-TW', label: 'Chinese (Traditional)' },
    { value: 'ru-RU', label: 'Russian' },
    { value: 'pt-BR', label: 'Portuguese (Brazil)' },
    { value: 'hi-IN', label: 'Hindi' },
  ];

  // Pass transcript to parent component when it changes
  useEffect(() => {
    if (transcript) {
      onTranscriptUpdate && onTranscriptUpdate(transcript);
    }
  }, [transcript, onTranscriptUpdate]);

  // Handle toggling speech recognition
  const toggleListening = () => {
    if (isListening) {
      stopListening();
    } else {
      startListening({ 
        language, 
        continuous, 
        interimResults, 
        maxAlternatives 
      }).catch(error => {
        toast({
          title: 'Speech recognition error',
          description: error.message || 'Could not start speech recognition',
          status: 'error',
          duration: 5000,
          isClosable: true,
        });
      });
    }
  };

  // Display a message if speech recognition is not supported
  if (!supportsSpeechRecognition) {
    return (
      <Box p={4} borderWidth="1px" borderRadius="lg">
        <Heading size="md">Speech Recognition Not Supported</Heading>
        <Text mt={2}>
          Your browser does not support the Web Speech API.
          Please try using a modern browser like Chrome, Edge, or Safari.
        </Text>
      </Box>
    );
  }

  return (
    <Box p={4} borderWidth="1px" borderRadius="lg" shadow="md">
      <Heading size="md">Speech Recognition</Heading>
      
      <Flex mt={4} direction={{ base: 'column', md: 'row' }} gap={4}>
        <Box flex={1}>
          <FormControl display="flex" alignItems="center" mb={3}>
            <FormLabel htmlFor="continuous-mode" mb="0">
              Continuous Mode
            </FormLabel>
            <Switch 
              id="continuous-mode" 
              isChecked={continuous}
              onChange={() => setContinuous(!continuous)}
            />
          </FormControl>
          
          <FormControl display="flex" alignItems="center" mb={3}>
            <FormLabel htmlFor="interim-results" mb="0">
              Interim Results
            </FormLabel>
            <Switch 
              id="interim-results" 
              isChecked={interimResults}
              onChange={() => setInterimResults(!interimResults)}
            />
          </FormControl>
        </Box>
        
        <Box flex={1}>
          <FormControl mb={3}>
            <FormLabel>Language</FormLabel>
            <Select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
            >
              {availableLanguages.map((lang) => (
                <option key={lang.value} value={lang.value}>
                  {lang.label}
                </option>
              ))}
            </Select>
          </FormControl>
          
          <FormControl mb={3}>
            <FormLabel>Max Alternatives</FormLabel>
            <Select
              value={maxAlternatives}
              onChange={(e) => setMaxAlternatives(Number(e.target.value))}
            >
              {[1, 2, 3, 4, 5].map((num) => (
                <option key={num} value={num}>
                  {num}
                </option>
              ))}
            </Select>
          </FormControl>
        </Box>
      </Flex>
      
      <Box 
        mt={4} 
        p={3} 
        bg={isListening ? 'blue.50' : 'gray.50'} 
        borderRadius="md" 
        minHeight="100px"
        borderWidth="1px"
        borderColor={isListening ? 'blue.200' : 'gray.200'}
      >
        <Text>{transcript || 'Speak to see your words here...'}</Text>
        {confidence > 0 && (
          <Text fontSize="sm" color="gray.500" mt={2}>
            Confidence: {(confidence * 100).toFixed(1)}%
          </Text>
        )}
      </Box>
      
      <Button
        mt={4}
        colorScheme={isListening ? 'red' : 'blue'}
        leftIcon={isListening ? <FaMicrophoneSlash /> : <FaMicrophone />}
        onClick={toggleListening}
        width="full"
      >
        {isListening ? 'Stop Listening' : 'Start Listening'}
      </Button>
    </Box>
  );
};

export default SpeechRecognitionComponent;

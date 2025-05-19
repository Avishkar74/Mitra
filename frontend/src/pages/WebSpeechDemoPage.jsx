import React, { useState } from 'react';
import {
  Box,
  Container,
  Heading,
  Text,
  Tabs,
  TabList,
  TabPanels,
  Tab,
  TabPanel,
  Divider,
  Link,
  Alert,
  AlertIcon,
  AlertTitle,
  AlertDescription,
  HStack,
  Badge,
  useColorModeValue,
  VStack
} from '@chakra-ui/react';
import SpeechRecognitionComponent from '../components/SpeechRecognitionComponent';
import TextToSpeechComponent from '../components/TextToSpeechComponent';
import { ExternalLinkIcon } from '@chakra-ui/icons';

const WebSpeechDemoPage = () => {
  const [recognizedText, setRecognizedText] = useState('');
  const bgColor = useColorModeValue('blue.50', 'blue.900');
  const borderColor = useColorModeValue('blue.200', 'blue.700');
  
  // Handle transcript updates from speech recognition component
  const handleTranscriptUpdate = (transcript) => {
    setRecognizedText(transcript);
  };
  
  return (
    <Container maxW="container.xl" py={8}>
      <Box mb={8} textAlign="center">
        <Heading as="h1" size="xl" mb={2}>Web Speech API Integration</Heading>
        <Text fontSize="lg" color="gray.500">
          Browser-native speech recognition and synthesis for Mitra
        </Text>
      </Box>
      
      <Alert status="info" mb={8} borderRadius="md">
        <AlertIcon />
        <VStack align="start">
          <AlertTitle>Browser Support Required</AlertTitle>
          <AlertDescription>
            This feature uses the Web Speech API which is best supported in Chrome, Edge, and Safari. 
            Some browsers may have limited functionality or require permission to access your microphone.
          </AlertDescription>
        </VStack>
      </Alert>
      
      <Tabs variant="enclosed" colorScheme="blue">
        <TabList>
          <Tab>Speech Recognition</Tab>
          <Tab>Text-to-Speech</Tab>
          <Tab>About Web Speech API</Tab>
        </TabList>
        
        <TabPanels>
          <TabPanel>
            <SpeechRecognitionComponent onTranscriptUpdate={handleTranscriptUpdate} />
            
            {recognizedText && (
              <Box mt={8}>
                <Heading size="md" mb={2}>Recognition Results</Heading>
                <Box 
                  p={4} 
                  borderWidth="1px" 
                  borderRadius="md" 
                  bg={bgColor} 
                  borderColor={borderColor}
                >
                  <Text>{recognizedText}</Text>
                </Box>
              </Box>
            )}
          </TabPanel>
          
          <TabPanel>
            <TextToSpeechComponent />
          </TabPanel>
          
          <TabPanel>
            <Box>
              <Heading size="md" mb={4}>About the Web Speech API</Heading>
              <Text mb={4}>
                The Web Speech API provides speech recognition and speech synthesis capabilities directly 
                in web browsers without the need for external services like Google Cloud Speech.
              </Text>
              
              <Divider my={4} />
              
              <Heading size="sm" mb={2}>Key Features:</Heading>
              <HStack wrap="wrap" spacing={2} mb={4}>
                <Badge colorScheme="green">No API Keys Required</Badge>
                <Badge colorScheme="green">Browser Native</Badge>
                <Badge colorScheme="green">Real-time Recognition</Badge>
                <Badge colorScheme="green">Multiple Languages</Badge>
                <Badge colorScheme="green">Voice Selection</Badge>
              </HStack>
              
              <Heading size="sm" mb={2}>Advantages:</Heading>
              <Text mb={4}>
                <ul>
                  <li>No need for external API credentials</li>
                  <li>No usage quotas or billing concerns</li>
                  <li>Privacy-friendly (processing happens locally in many cases)</li>
                  <li>Low latency for real-time applications</li>
                  <li>Works offline for speech synthesis in most browsers</li>
                </ul>
              </Text>
              
              <Heading size="sm" mb={2}>Limitations:</Heading>
              <Text mb={4}>
                <ul>
                  <li>Browser support varies (best in Chrome, Edge, and Safari)</li>
                  <li>Recognition quality may not match cloud services</li>
                  <li>Requires user permission for microphone access</li>
                  <li>May have limited language support compared to cloud services</li>
                </ul>
              </Text>
              
              <Divider my={4} />
              
              <Text>
                Learn more about the Web Speech API:
                <Link 
                  href="https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API" 
                  isExternal 
                  color="blue.500" 
                  ml={2}
                >
                  MDN Documentation <ExternalLinkIcon mx="2px" />
                </Link>
              </Text>
            </Box>
          </TabPanel>
        </TabPanels>
      </Tabs>
    </Container>
  );
};

export default WebSpeechDemoPage;

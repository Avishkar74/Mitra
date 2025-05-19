import React, { useState, useEffect } from 'react';
import { 
  Box, 
  Button, 
  Heading, 
  Text, 
  Textarea, 
  Select, 
  FormControl, 
  FormLabel, 
  Slider,
  SliderTrack,
  SliderFilledTrack,
  SliderThumb,
  Flex,
  useToast
} from '@chakra-ui/react';
import { FaVolumeUp, FaStop } from 'react-icons/fa';
import { useWebSpeech } from '../hooks/useWebSpeech';

const TextToSpeechComponent = () => {
  const toast = useToast();
  const {
    availableVoices,
    selectedVoice,
    setSelectedVoice,
    speak,
    cancel,
    isSpeaking,
    supportsSpeechSynthesis
  } = useWebSpeech();

  const [text, setText] = useState('Hello! This is a test of the Web Speech API text-to-speech functionality in Mitra. How does my voice sound?');
  const [rate, setRate] = useState(1);
  const [pitch, setPitch] = useState(1);
  const [volume, setVolume] = useState(1);
  const [filteredVoices, setFilteredVoices] = useState([]);
  const [languageFilter, setLanguageFilter] = useState('');

  // Get unique language codes from available voices
  const languages = [...new Set(availableVoices.map(voice => voice.lang.split('-')[0]))].sort();
  
  // Filter voices when language filter changes
  useEffect(() => {
    if (!languageFilter) {
      setFilteredVoices(availableVoices);
    } else {
      const filtered = availableVoices.filter(voice => 
        voice.lang.startsWith(languageFilter)
      );
      setFilteredVoices(filtered);
      
      // If current selected voice is not in filtered list, select the first one
      if (filtered.length > 0 && selectedVoice && 
          !filtered.some(voice => voice.voiceURI === selectedVoice.voiceURI)) {
        setSelectedVoice(filtered[0]);
      }
    }
  }, [languageFilter, availableVoices, selectedVoice, setSelectedVoice]);

  const handleSpeak = () => {
    if (!text.trim()) {
      toast({
        title: 'Empty text',
        description: 'Please enter some text to speak',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    speak(text, {
      voice: selectedVoice,
      rate,
      pitch,
      volume
    }).catch(error => {
      toast({
        title: 'Speech synthesis error',
        description: error.message || 'Could not synthesize speech',
        status: 'error',
        duration: 5000,
        isClosable: true,
      });
    });
  };

  // Display a message if speech synthesis is not supported
  if (!supportsSpeechSynthesis) {
    return (
      <Box p={4} borderWidth="1px" borderRadius="lg">
        <Heading size="md">Text-to-Speech Not Supported</Heading>
        <Text mt={2}>
          Your browser does not support the Web Speech API's Speech Synthesis.
          Please try using a modern browser like Chrome, Edge, or Safari.
        </Text>
      </Box>
    );
  }

  return (
    <Box p={4} borderWidth="1px" borderRadius="lg" shadow="md">
      <Heading size="md">Text-to-Speech</Heading>
      
      <Textarea
        mt={4}
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Enter text to be spoken..."
        size="md"
        rows={4}
      />
      
      <Flex mt={4} direction={{ base: 'column', md: 'row' }} gap={4}>
        <Box flex={1}>
          <FormControl mb={3}>
            <FormLabel>Language Filter</FormLabel>
            <Select
              value={languageFilter}
              onChange={(e) => setLanguageFilter(e.target.value)}
              placeholder="All Languages"
            >
              {languages.map((lang) => (
                <option key={lang} value={lang}>
                  {new Intl.DisplayNames(['en'], { type: 'language' }).of(lang)}
                </option>
              ))}
            </Select>
          </FormControl>
          
          <FormControl>
            <FormLabel>Voice</FormLabel>
            <Select
              value={selectedVoice?.voiceURI}
              onChange={(e) => {
                const selected = filteredVoices.find(v => v.voiceURI === e.target.value);
                if (selected) {
                  setSelectedVoice(selected);
                }
              }}
              placeholder="Select voice"
              isDisabled={filteredVoices.length === 0}
            >
              {filteredVoices.map((voice) => (
                <option key={voice.voiceURI} value={voice.voiceURI}>
                  {voice.name} ({voice.lang})
                </option>
              ))}
            </Select>
          </FormControl>
        </Box>
        
        <Box flex={1}>
          <FormControl mb={3}>
            <FormLabel>Rate: {rate.toFixed(1)}</FormLabel>
            <Slider
              value={rate}
              min={0.5}
              max={2}
              step={0.1}
              onChange={(val) => setRate(val)}
            >
              <SliderTrack>
                <SliderFilledTrack />
              </SliderTrack>
              <SliderThumb />
            </Slider>
          </FormControl>
          
          <FormControl mb={3}>
            <FormLabel>Pitch: {pitch.toFixed(1)}</FormLabel>
            <Slider
              value={pitch}
              min={0.5}
              max={2}
              step={0.1}
              onChange={(val) => setPitch(val)}
            >
              <SliderTrack>
                <SliderFilledTrack />
              </SliderTrack>
              <SliderThumb />
            </Slider>
          </FormControl>
          
          <FormControl>
            <FormLabel>Volume: {volume.toFixed(1)}</FormLabel>
            <Slider
              value={volume}
              min={0}
              max={1}
              step={0.1}
              onChange={(val) => setVolume(val)}
            >
              <SliderTrack>
                <SliderFilledTrack />
              </SliderTrack>
              <SliderThumb />
            </Slider>
          </FormControl>
        </Box>
      </Flex>
      
      <Flex mt={4} gap={4}>
        <Button
          colorScheme="blue"
          leftIcon={<FaVolumeUp />}
          onClick={handleSpeak}
          isDisabled={isSpeaking || !selectedVoice}
          flex={1}
        >
          Speak
        </Button>
        
        <Button
          colorScheme="red"
          leftIcon={<FaStop />}
          onClick={cancel}
          isDisabled={!isSpeaking}
          flex={1}
        >
          Stop
        </Button>
      </Flex>
    </Box>
  );
};

export default TextToSpeechComponent;

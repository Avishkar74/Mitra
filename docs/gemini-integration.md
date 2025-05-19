# Gemini API Integration for Mitra

This document explains how to set up and use the Gemini API integration in the Mitra project.

## Setup Instructions

1. **Get a Gemini API Key**:
   - Visit the Google AI Studio at https://aistudio.google.com/
   - Create or sign in to your account
   - Go to API Keys section and create a new API Key

2. **Configure Backend Environment**:
   - Copy the `.env.example` file to `.env` in the backend directory
   - Add your Gemini API key to the `.env` file:
     ```
     GEMINI_API_KEY=your_api_key_here
     ```

3. **Install Dependencies**:
   - Ensure you have the required Python packages installed:
     ```bash
     pip install google-generativeai python-dotenv
     ```

## Features Implemented

### 1. Code Analysis

The Gemini API analyzes code submissions and provides feedback on:
- Syntax issues
- Logic errors
- Efficiency considerations
- Best practices

### 2. Test Case Validation

Gemini validates code against test cases and provides:
- Pass/fail status for each test case
- Expected vs. actual outputs
- Explanations of failures

### 3. AI Question Answering

Users can ask questions about their code or the problem, and Gemini provides:
- Explanations of concepts
- Guidance on solving the problem
- Tips on improving the solution

## Usage Guide

1. **Code Analysis**:
   - Write your code in the editor
   - Click the "Analyze Code" button
   - Review the AI feedback

2. **Test Validation**:
   - Write your solution in the editor
   - Click the "Run Test Cases" button
   - View the results of each test case

3. **Ask Questions**:
   - Use the AI Avatar interface to ask questions
   - Get personalized guidance on your specific code

## Technical Implementation

The integration uses:
- `gemini-pro` model for general text generation
- `gemini-pro-code` model for code-specific tasks
- Structured JSON responses for consistent UI integration
- Asynchronous API calls for better performance

## Troubleshooting

If you encounter issues:
1. Verify your API key is correct in the `.env` file
2. Check network connections
3. Look for error messages in the backend logs
4. Ensure you're within usage limits for the Gemini API

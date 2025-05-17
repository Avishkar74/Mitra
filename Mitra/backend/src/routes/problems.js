const express = require('express');
const router = express.Router();
const { 
  getAllProblems,
  getProblemById,
  searchProblems,
  getUserProfile
} = require('../controllers/problemController');

// Get all problems with optional filters
router.get('/', getAllProblems);

// Get a specific problem by titleSlug
router.get('/problem/:titleSlug', getProblemById);

// Search problems
router.get('/search/:query', searchProblems);

// Get user profile and stats
router.get('/user/:username', getUserProfile);

module.exports = router; 
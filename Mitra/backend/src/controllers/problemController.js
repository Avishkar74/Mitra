const leetcodeService = require('../services/leetcodeService');

// Get all problems with optional filters
exports.getAllProblems = async (req, res) => {
  try {
    const { difficulty, tags, page = 1, limit = 50 } = req.query;
    
    // Get problems from LeetCode
    const problems = await leetcodeService.getProblems({
      limit: parseInt(limit),
      skip: (page - 1) * limit,
      filters: {
        difficulty: difficulty ? difficulty.charAt(0).toUpperCase() + difficulty.slice(1).toLowerCase() : undefined,
        tags: tags ? tags.split(',') : undefined
      }
    });

    // Format response according to ProblemList interface
    const formattedResponse = {
      success: true,
      data: {
        total: problems.total,
        questions: problems.questions.map(q => ({
          acRate: q.acRate,
          difficulty: q.difficulty,
          hasSolution: q.hasSolution,
          hasVideoSolution: q.hasVideoSolution,
          isPaidOnly: q.isPaidOnly,
          questionFrontendId: q.questionFrontendId,
          status: q.status,
          title: q.title,
          titleSlug: q.titleSlug,
          topicTags: q.topicTags
        }))
      },
      pagination: {
        page: parseInt(page),
        limit: parseInt(limit),
        total: problems.total
      }
    };

    res.json(formattedResponse);
  } catch (error) {
    console.error('Error fetching problems:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to fetch problems'
    });
  }
};

// Get a specific problem by ID
exports.getProblemById = async (req, res) => {
  try {
    const { titleSlug } = req.params;
    const problem = await leetcodeService.getProblem(titleSlug);

    if (!problem) {
      return res.status(404).json({
        success: false,
        error: 'Problem not found'
      });
    }

    // Format response according to Problem interface
    const formattedProblem = {
      questionId: problem.questionId,
      questionFrontendId: problem.questionFrontendId,
      title: problem.title,
      titleSlug: problem.titleSlug,
      content: problem.content,
      difficulty: problem.difficulty,
      likes: problem.likes,
      dislikes: problem.dislikes,
      isPaidOnly: problem.isPaidOnly,
      topicTags: problem.topicTags,
      codeSnippets: problem.codeSnippets,
      hints: problem.hints,
      sampleTestCase: problem.sampleTestCase,
      exampleTestcases: problem.exampleTestcases,
      stats: problem.stats,
      similarQuestions: problem.similarQuestions
    };

    res.json({
      success: true,
      data: formattedProblem
    });
  } catch (error) {
    console.error('Error fetching problem:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to fetch problem'
    });
  }
};

// Search problems
exports.searchProblems = async (req, res) => {
  try {
    const { query } = req.params;
    const { page = 1, limit = 20 } = req.query;

    const searchResults = await leetcodeService.searchProblems({
      query,
      limit: parseInt(limit),
      skip: (page - 1) * limit
    });

    const formattedResponse = {
      success: true,
      data: searchResults,
      pagination: {
        page: parseInt(page),
        limit: parseInt(limit)
      }
    };

    res.json(formattedResponse);
  } catch (error) {
    console.error('Error searching problems:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to search problems'
    });
  }
};

// Get user profile and stats
exports.getUserProfile = async (req, res) => {
  try {
    const { username } = req.params;
    const userProfile = await leetcodeService.getUserProfile(username);

    if (!userProfile || !userProfile.matchedUser) {
      return res.status(404).json({
        success: false,
        error: 'User not found'
      });
    }

    // Format response according to UserProfile interface
    const formattedProfile = {
      success: true,
      data: {
        allQuestionsCount: userProfile.allQuestionsCount,
        matchedUser: userProfile.matchedUser,
        recentSubmissions: userProfile.recentSubmissionList
      }
    };

    res.json(formattedProfile);
  } catch (error) {
    console.error('Error fetching user profile:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to fetch user profile'
    });
  }
};
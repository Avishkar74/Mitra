import type { CodingQuestion } from '../types/questions';

/**
 * Mock data for coding questions
 * In the future, this will be replaced with data from the backend API
 */

export const mockQuestions: CodingQuestion[] = [
  {
    id: 1,
    title: 'Two Sum',
    description: 'Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.\n\nYou may assume that each input would have exactly one solution, and you may not use the same element twice.',
    difficulty: 'easy',
    category: 'arrays',
    constraints: [
      '2 <= nums.length <= 10^4',
      '-10^9 <= nums[i] <= 10^9',
      '-10^9 <= target <= 10^9',
      'Only one valid answer exists.'
    ],
    examples: [
      {
        input: 'nums = [2,7,11,15], target = 9',
        output: '[0,1]',
        explanation: 'Because nums[0] + nums[1] == 9, we return [0, 1].'
      },
      {
        input: 'nums = [3,2,4], target = 6',
        output: '[1,2]'
      }
    ],
    testCases: [
      {
        input: '[2,7,11,15], 9',
        output: '[0,1]'
      },
      {
        input: '[3,2,4], 6',
        output: '[1,2]'
      },
      {
        input: '[3,3], 6',
        output: '[0,1]'
      }
    ],
    solutionTemplate: {
      java: 'class Solution {\n    public int[] twoSum(int[] nums, int target) {\n        // Write your solution here\n        \n    }\n}',
      python: 'def twoSum(nums, target):\n    # Write your solution here\n    ',
      javascript: 'function twoSum(nums, target) {\n    // Write your solution here\n    \n}',
      cpp: 'vector<int> twoSum(vector<int>& nums, int target) {\n    // Write your solution here\n    \n}'
    }
  },
  
  {
    id: 2,
    title: 'Valid Parentheses',
    description: 'Given a string s containing just the characters \'(\', \')\', \'{\', \'}\', \'[\' and \']\', determine if the input string is valid.\n\nAn input string is valid if:\n\n1. Open brackets must be closed by the same type of brackets.\n2. Open brackets must be closed in the correct order.',
    difficulty: 'easy',
    category: 'stacks',
    constraints: [
      '1 <= s.length <= 10^4',
      's consists of parentheses only \'()[]{}\''
    ],
    examples: [
      {
        input: 's = "()"',
        output: 'true'
      },
      {
        input: 's = "()[]{}"',
        output: 'true'
      },
      {
        input: 's = "(]"',
        output: 'false'
      }
    ],
    testCases: [
      {
        input: '"()"',
        output: 'true'
      },
      {
        input: '"()[]{}"',
        output: 'true'
      },
      {
        input: '"(]"',
        output: 'false'
      }
    ],
    solutionTemplate: {
      java: 'class Solution {\n    public boolean isValid(String s) {\n        // Write your solution here\n        \n    }\n}',
      python: 'def isValid(s):\n    # Write your solution here\n    ',
      javascript: 'function isValid(s) {\n    // Write your solution here\n    \n}',
      cpp: 'bool isValid(string s) {\n    // Write your solution here\n    \n}'
    }
  },
  
  // Add one medium and one hard example
  {
    id: 3,
    title: 'Longest Substring Without Repeating Characters',
    description: 'Given a string s, find the length of the longest substring without repeating characters.',
    difficulty: 'medium',
    category: 'strings',
    constraints: [
      '0 <= s.length <= 5 * 10^4',
      's consists of English letters, digits, symbols and spaces.'
    ],
    examples: [
      {
        input: 's = "abcabcbb"',
        output: '3',
        explanation: 'The answer is "abc", with the length of 3.'
      },
      {
        input: 's = "bbbbb"',
        output: '1',
        explanation: 'The answer is "b", with the length of 1.'
      }
    ],
    testCases: [
      {
        input: '"abcabcbb"',
        output: '3'
      },
      {
        input: '"bbbbb"',
        output: '1'
      },
      {
        input: '"pwwkew"',
        output: '3'
      }
    ],
    solutionTemplate: {
      java: 'class Solution {\n    public int lengthOfLongestSubstring(String s) {\n        // Write your solution here\n        \n    }\n}',
      python: 'def lengthOfLongestSubstring(s):\n    # Write your solution here\n    ',
      javascript: 'function lengthOfLongestSubstring(s) {\n    // Write your solution here\n    \n}',
      cpp: 'int lengthOfLongestSubstring(string s) {\n    // Write your solution here\n    \n}'
    }
  },
  
  {
    id: 4,
    title: 'Merge k Sorted Lists',
    description: 'You are given an array of k linked-lists lists, each linked-list is sorted in ascending order.\n\nMerge all the linked-lists into one sorted linked-list and return it.',
    difficulty: 'hard',
    category: 'linked-lists',
    constraints: [
      'k == lists.length',
      '0 <= k <= 10^4',
      '0 <= lists[i].length <= 500',
      '-10^4 <= lists[i][j] <= 10^4',
      'lists[i] is sorted in ascending order.',
      'The sum of lists[i].length won\'t exceed 10^4.'
    ],
    examples: [
      {
        input: 'lists = [[1,4,5],[1,3,4],[2,6]]',
        output: '[1,1,2,3,4,4,5,6]',
        explanation: 'The linked-lists are merged into one list: 1->1->2->3->4->4->5->6'
      },
      {
        input: 'lists = []',
        output: '[]'
      }
    ],
    testCases: [
      {
        input: '[[1,4,5],[1,3,4],[2,6]]',
        output: '[1,1,2,3,4,4,5,6]'
      },
      {
        input: '[]',
        output: '[]'
      },
      {
        input: '[[]]',
        output: '[]'
      }
    ],
    solutionTemplate: {
      java: 'class Solution {\n    public ListNode mergeKLists(ListNode[] lists) {\n        // Write your solution here\n        \n    }\n}',
      python: 'def mergeKLists(lists):\n    # Write your solution here\n    ',
      javascript: 'function mergeKLists(lists) {\n    // Write your solution here\n    \n}',
      cpp: 'ListNode* mergeKLists(vector<ListNode*>& lists) {\n    // Write your solution here\n    \n}'
    }
  }
];

// Export a function to get questions by difficulty
export const getQuestionsByDifficulty = (difficulty: 'easy' | 'medium' | 'hard' | 'all') => {
  if (difficulty === 'all') {
    return mockQuestions;
  }
  
  return mockQuestions.filter(question => question.difficulty === difficulty);
};

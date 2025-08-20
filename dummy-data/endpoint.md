# AI Engineer Endpoints - JSON Examples

## Endpoint 1: Submit Attendee Data for Processing

**Endpoint:** `POST /ai/attendees/process`

**Description:** Submit individual attendee information for AI processing/training. No response expected.

**Request Body Example:**
```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "attendee": {
    "attendeeId": "123e4567-e89b-12d3-a456-426614174000",
      "userName": "Alice Johnson",
      "profession": {
        "name": "Software Engineer",
        "categoryName": "Technology"
      },
      "goalsCategory": {
        "name": "Career Development"
      },
      "answers": [
        {
          "question": "What are your primary career goals?",
          "questionType": "MULTI_SELECT",
          "answerLabel": "Learn new technologies",
          "rank": null,
          "weight": null,
          "textValue": null,
          "numberValue": null,
          "dateValue": null
        },
        {
          "question": "What are your primary career goals?",
          "questionType": "MULTI_SELECT",
          "answerLabel": "Network with peers",
          "rank": null,
          "weight": null,
          "textValue": null,
          "numberValue": null,
          "dateValue": null
        },
        {
          "question": "How many years of experience do you have?",
          "questionType": "NUMBER",
          "answerLabel": null,
          "rank": null,
          "weight": null,
          "textValue": null,
          "numberValue": 5,
          "dateValue": null
        },
        {
          "question": "Describe your ideal collaboration style",
          "questionType": "FREE_TEXT",
          "answerLabel": null,
          "rank": null,
          "weight": null,
          "textValue": "I prefer structured communication with clear goals and regular check-ins. I work best in small teams where everyone has defined roles.",
          "numberValue": null,
          "dateValue": null
        },
        {
          "question": "Rate your interest in leadership roles",
          "questionType": "SCALE",
          "answerLabel": null,
          "rank": null,
          "weight": null,
          "textValue": null,
          "numberValue": 8,
          "dateValue": null
        }
      ]
    }
  }
}
```

**Expected Response:**
```json
{
  "message": "Attendee data processed successfully",
  "status": "success"
}
```

---

## Endpoint 2: Generate Recommendations

**Endpoint:** `POST /ai/attendees/recommendations`

**Description:** Submit individual attendee information and receive AI-generated recommendations for networking matches with other attendees in the same event.

**Request Body Example:**
```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "attendee": {
    "attendeeId": "123e4567-e89b-12d3-a456-426614174000",
      "userName": "Alice Johnson",
      "profession": {
        "name": "Software Engineer",
        "categoryName": "Technology"
      },
      "goalsCategory": {
        "name": "Career Development"
      },
      "answers": [
        {
          "question": "What are your primary career goals?",
          "questionType": "MULTI_SELECT",
          "answerLabel": "Learn new technologies",
          "rank": null,
          "weight": null,
          "textValue": null,
          "numberValue": null,
          "dateValue": null
        },
        {
          "question": "What are your primary career goals?",
          "questionType": "MULTI_SELECT",
          "answerLabel": "Network with peers",
          "rank": null,
          "weight": 0.9,
          "textValue": null,
          "numberValue": null,
          "dateValue": null
        },
        {
          "question": "How many years of experience do you have?",
          "questionType": "NUMBER",
          "answerLabel": null,
          "rank": null,
          "weight": null,
          "textValue": null,
          "numberValue": 5,
          "dateValue": null
        },
        {
          "question": "Describe your ideal collaboration style",
          "questionType": "FREE_TEXT",
          "answerLabel": null,
          "rank": null,
          "weight": null,
          "textValue": "I prefer structured communication with clear goals and regular check-ins. I work best in small teams where everyone has defined roles.",
          "numberValue": null,
          "dateValue": null
        },
        {
          "question": "Rate your interest in leadership roles",
          "questionType": "SCALE",
          "answerLabel": null,
          "rank": null,
          "weight": null,
          "textValue": null,
          "numberValue": 8,
          "dateValue": null
        }
      ]
    }
  }
}
```

**Expected Response:**
```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "recommendations": [
    {
      "sourceAttendeeId": "123e4567-e89b-12d3-a456-426614174000",
      "targetAttendeeId": "234e5678-e89b-12d3-a456-426614174011",
      "score": 0.8450,
      "reasoning": "Both attendees work in technology roles and show complementary skills. Alice's software engineering background pairs well with Bob's UX design expertise. Alice's interest in learning new technologies aligns with Bob's skill development goals in user research and prototyping."
    },
    {
      "sourceAttendeeId": "123e4567-e89b-12d3-a456-426614174000",
      "targetAttendeeId": "345e6789-e89b-12d3-a456-426614174018",
      "score": 0.7250,
      "reasoning": "Alice and Carol both focus on career development and work in technology. Carol's product management experience and leadership goals could provide valuable mentorship opportunities for Alice's networking and technology learning objectives."
    },
    {
      "sourceAttendeeId": "234e5678-e89b-12d3-a456-426614174011",
      "targetAttendeeId": "123e4567-e89b-12d3-a456-426614174000",
      "score": 0.7800,
      "reasoning": "Bob's UX design skills complement Alice's software engineering background. Their collaboration could bridge the gap between technical implementation and user experience design. Both value structured communication and defined roles."
    },
    {
      "sourceAttendeeId": "234e5678-e89b-12d3-a456-426614174011",
      "targetAttendeeId": "345e6789-e89b-12d3-a456-426614174018",
      "score": 0.6900,
      "reasoning": "Bob's UX design skills align well with Carol's product management role. Carol's experience could help Bob understand the strategic aspects of design decisions, while Bob's user research interests support Carol's product development needs."
    },
    {
      "sourceAttendeeId": "345e6789-e89b-12d3-a456-426614174018",
      "targetAttendeeId": "123e4567-e89b-12d3-a456-426614174000",
      "score": 0.7100,
      "reasoning": "Carol's leadership experience and product management background could provide valuable mentorship for Alice's career development goals. Their shared focus on technology and career growth creates a strong foundation for meaningful networking."
    },
    {
      "sourceAttendeeId": "345e6789-e89b-12d3-a456-426614174018",
      "targetAttendeeId": "234e5678-e89b-12d3-a456-426614174011",
      "score": 0.6650,
      "reasoning": "Carol's product management experience complements Bob's UX design focus. Carol could benefit from Bob's user research skills for product validation, while Bob could gain insights into product strategy and roadmap planning from Carol's leadership experience."
    }
  ]
}
```

---

## Data Structure Notes

### Attendee Object Fields:
- **attendeeId**: Unique identifier for the attendee
- **userId**: User ID if registered user, null if visitor
- **userName, userEmail**: Basic user information
- **nickname**: Optional preferred name
- **linkedinUsername**: LinkedIn profile handle
- **photoLink**: Profile photo URL
- **profession**: Profession name and category name
- **goalsCategory**: Selected goals category name
- **answers**: Array of all question responses

### Answer Object Fields:
- **question**: Full question text
- **questionType**: Type of question (SINGLE_CHOICE, MULTI_SELECT, etc.)
- **answerLabel**: Text of selected option (for choice-based questions)
- **rank**: Ranking value (for ranked questions)
- **weight**: Always null (not currently used)
- **textValue**: Free text response
- **numberValue**: Numeric response
- **dateValue**: Date response (ISO 8601 format)

### Recommendation Response Fields:
- **eventId**: Event identifier
- **sourceAttendeeId**: Attendee requesting recommendations
- **targetAttendeeId**: Recommended attendee to connect with
- **score**: Compatibility score (0-1, up to 4 decimal places)
- **reasoning**: AI-generated explanation for the match

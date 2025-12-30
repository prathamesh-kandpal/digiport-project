const mongoose = require('mongoose');

const EventSchema = new mongoose.Schema({
  name: {
    type: String,
    required: true
  },
  description: {
    type: String,
    required: true
  },
  eventType: {
    type: String,
    enum: ['Classroom', 'Training', 'Concert', 'Conference', 'Auction'],
    required: true
  },
  scheduledTime: {
    type: Date,
    required: true
  },
  duration: {
    type: Number,
    default: 60
  },
  status: {
    type: String,
    enum: ['Draft', 'Scheduled', 'Live', 'Completed', 'Cancelled'],
    default: 'Draft'
  },
  streamUrl: {
    type: String
  },
  maxParticipants: {
    type: Number,
    default: 100
  },
  privacy: {
    type: String,
    enum: ['Public', 'Private', 'Invite-only'],
    default: 'Public'
  },
  recordingEnabled: {
    type: Boolean,
    default: false
  },
  thumbnail: {
    type: String
  },
  tags: [{
    type: String
  }],
  createdBy: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  participants: [{
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User'
    },
    role: {
      type: String,
      enum: ['Provider', 'Consumer', 'Moderator'],
      default: 'Consumer'
    },
    joinedAt: Date
  }],
  invitationCode: {
    type: String,
    unique: true
  }
}, {
  timestamps: true
});

module.exports = mongoose.model('Event', EventSchema);

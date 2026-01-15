import api from './api'

export const ActivityService = {
    getAll(params = {}) {
        return api.get('/activities/', { params })
    },
    
    getById(id) {
        return api.get(`/activities/${id}/`)
    },
    
    create(data) {
        return api.post('/activities/', data)
    },
    
    update(id, data) {
        return api.put(`/activities/${id}/`, data)
    },
    
    delete(id) {
        return api.delete(`/activities/${id}/`)
    },
    
    getStats() {
        return api.get('/activities/stats/')
    },
    
    getRecent() {
        return api.get('/activities/recent/')
    },
    
    getFollowups() {
        return api.get('/activities/followups/')
    },
    
    getTimeline(params = {}) {
        return api.get('/activities/timeline/', { params })
    },
    
    markFollowupCompleted(id, notes = '') {
        return api.post(`/activities/${id}/mark_followup_completed/`, { notes })
    },
    
    getActivityTypes() {
        return [
            { value: 'call', text: 'Phone Call', icon: 'mdi-phone', color: 'blue' },
            { value: 'email', text: 'Email', icon: 'mdi-email', color: 'green' },
            { value: 'meeting', text: 'Meeting', icon: 'mdi-calendar', color: 'orange' },
            { value: 'note', text: 'Internal Note', icon: 'mdi-note', color: 'grey' },
            { value: 'task_created', text: 'Task Created', icon: 'mdi-checkbox-marked-circle-plus', color: 'purple' },
            { value: 'task_completed', text: 'Task Completed', icon: 'mdi-check-circle', color: 'teal' },
            { value: 'deal_created', text: 'Deal Created', icon: 'mdi-handshake', color: 'indigo' },
            { value: 'deal_updated', text: 'Deal Updated', icon: 'mdi-update', color: 'deep-orange' },
            { value: 'other', text: 'Other', icon: 'mdi-dots-horizontal', color: 'brown' },
        ]
    },
    
    getDirectionOptions() {
        return [
            { value: 'incoming', text: 'Incoming' },
            { value: 'outgoing', text: 'Outgoing' },
        ]
    }
}
// Audio Recorder for Dash
let mediaRecorder;
let audioChunks = [];
let audioStream;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('Audio recorder initialized');
});

// Start recording function
window.startAudioRecording = function() {
    navigator.mediaDevices.getUserMedia({ audio: true })
        .then(stream => {
            audioStream = stream;
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];
            
            mediaRecorder.addEventListener("dataavailable", event => {
                audioChunks.push(event.data);
            });
            
            mediaRecorder.addEventListener("stop", () => {
                const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                const reader = new FileReader();
                reader.readAsDataURL(audioBlob);
                reader.onloadend = () => {
                    const audioData = reader.result;
                    console.log('Audio data ready, size:', audioData.length);
                    
                    // Use Dash's setProps method to update the store
                    if (window.dash_clientside && window.dash_clientside.set_props) {
                        window.dash_clientside.set_props('audio-upload', { data: audioData });
                        console.log('Audio data sent to Dash callback');
                    } else {
                        console.error('dash_clientside.set_props not available');
                    }
                };
                
                // Stop all tracks
                if (audioStream) {
                    audioStream.getTracks().forEach(track => track.stop());
                }
            });
            
            mediaRecorder.start();
            console.log('Recording started');
        })
        .catch(error => {
            console.error('Error accessing microphone:', error);
            alert('Could not access microphone. Please grant permission and try again.');
        });
};

// Stop recording function
window.stopAudioRecording = function() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        console.log('Recording stopped');
    }
};


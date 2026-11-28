// ========================================
// SAFEHER AI - JAVASCRIPT FUNCTIONALITY
// ========================================
// 1. SELECT HTML ELEMENTS
const sosButton = document.getElementById("sosButton");
const voiceButton = document.getElementById("voiceButton");
const locationButton = document.getElementById("locationButton");
// 2. GLOBAL VARIABLES
let recognition = null;
let isListening = false;
let currentLocation = null;
// 3. DISTRESS KEYWORDS
const distressKeywords = [
    "help me",
    "save me",
    "i am in danger",
    "someone is following me",
    "i need help",
    "emergency",
    "leave me alone",
    "call the police",
    "stop following me",
    "please help"
];
// ========================================
// 4. SOS FUNCTIONALITY
// ========================================
sosButton.addEventListener("click", function () {
    const confirmSOS = confirm(
        "Are you in an emergency?\n\n" +
        "This will prepare an emergency alert."
    );
    if (confirmSOS) {
        activateEmergency("Manual SOS");
    }
});
function activateEmergency(source) {
    alert(
        "SAFEHER AI EMERGENCY ACTIVATED!\n\n" +
        "Activation method: " + source +
        "\n\nFetching your current location..."
    );
    getLocation(function (location) {
        const message =
            "SAFEHER AI EMERGENCY ALERT!\n\n" +
            "I may be in danger and need immediate assistance.\n\n" +
            "My current location:\n" +
            location.link;
        const shareLink =
            "https://wa.me/?text=" +
            encodeURIComponent(message);
        const openWhatsApp = confirm(
            "Your emergency message is ready.\n\n" +
            "Would you like to open WhatsApp to share it?"
        );
        if (openWhatsApp) {
            window.open(shareLink, "_blank");
        }
    });
}
// ========================================
// 5. GPS LOCATION FUNCTIONALITY
// ========================================
function getLocation(callback) {
    if (!navigator.geolocation) {
        alert("Geolocation is not supported by this browser.");
        return;
    }
    navigator.geolocation.getCurrentPosition(
        function (position) {
            const latitude = position.coords.latitude;
            const longitude = position.coords.longitude;
            currentLocation = {
                latitude: latitude,
                longitude: longitude,
                link: `https://www.google.com/maps?q=${latitude},${longitude}`
            };
            updateLocationDisplay();
            if (callback) {
                callback(currentLocation);
            }
        },
        function (error) {
            let errorMessage = "Unable to fetch location.";
            if (error.code === 1) {
                errorMessage = "Location permission denied. Please allow location access.";
            }
            else if (error.code === 2) {
                errorMessage = "Your location is currently unavailable.";
            }
            else if (error.code === 3) {
                errorMessage = "Location request timed out.";
            }
            alert(errorMessage);
        },
        {
            enableHighAccuracy: true,
            timeout: 15000,
            maximumAge: 0
        }
    );
}
// ========================================
// 6. UPDATE LOCATION ON DASHBOARD
// ========================================
function updateLocationDisplay() {
    const locationBox = document.querySelector(
        ".location-placeholder"
    );
    locationBox.innerHTML = `
        <span>⌖</span>
        <div>
            <strong>Location detected successfully</strong>
            <small>
                ${currentLocation.latitude.toFixed(5)},
                ${currentLocation.longitude.toFixed(5)}
            </small>
            <a href="${currentLocation.link}"
               target="_blank"
               rel="noopener noreferrer">
                Open in Google Maps
            </a>
        </div>
    `;
}
// LOCATION BUTTON
locationButton.addEventListener("click", function () {
    getLocation();
});
// ========================================
// 7. AI VOICE DISTRESS DETECTION
// ========================================
// Check browser support
const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;
if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = false;
    recognition.lang = "en-IN";
    // When microphone receives speech
    recognition.onresult = function (event) {
        const latestResult =
            event.results[event.results.length - 1];
        const spokenText =
            latestResult[0].transcript.toLowerCase().trim();
        console.log("Recognised speech:", spokenText);
        detectDistress(spokenText);
    };
    // Handle microphone errors
    recognition.onerror = function (event) {
        console.error("Speech recognition error:", event.error);
        if (event.error === "not-allowed") {
            alert("Please allow microphone access to use voice detection.");
        }
        if (event.error === "no-speech") {
            console.log("No speech detected.");
        }
    };
    // Update listening status
    recognition.onend = function () {
        if (isListening) {
            recognition.start();
        }
    };
}
// ========================================
// 8. DETECT DISTRESS KEYWORDS
// ========================================
function detectDistress(text) {
    const detectedKeyword = distressKeywords.find(
        keyword => text.includes(keyword)
    );
    if (detectedKeyword) {
        stopVoiceMonitoring();
        alert(
            "POTENTIAL DISTRESS SIGNAL DETECTED!\n\n" +
            "Recognised speech: " + text +
            "\n\nPlease confirm whether you need emergency assistance."
        );
        const confirmEmergency = confirm(
            "Do you need emergency assistance?"
        );
        if (confirmEmergency) {
            activateEmergency("AI Voice Detection");
        }
    }
}
// ========================================
// 9. START VOICE MONITORING
// ========================================
voiceButton.addEventListener("click", function () {
    if (!recognition) {
        alert(
            "Speech recognition is not supported in this browser. " +
            "Please try Google Chrome."
        );
        return;
    }
    if (!isListening) {
        try {
            isListening = true;
            recognition.start();
            voiceButton.innerText = "Stop voice monitoring";
            document.querySelector(".voice-status").innerHTML =
                '<span class="status-dot"></span> AI listening...';
        }
        catch (error) {
            isListening = false;
            console.error(error);
            alert("Unable to start microphone. Please try again.");
        }
    }
    else {
        stopVoiceMonitoring();
    }
});
// ========================================
// 10. STOP VOICE MONITORING
// ========================================
function stopVoiceMonitoring() {
    isListening = false;
    if (recognition) {

        recognition.stop();
    }
    voiceButton.innerText = "Start voice monitoring";
    document.querySelector(".voice-status").innerHTML =
        '<span class="status-dot grey"></span> Voice monitoring not started';
}
// ========================================
// END OF SAFEHER AI JAVASCRIPT
// ========================================

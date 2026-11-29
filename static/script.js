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
let lastDistressTime = 0;
const DISTRESS_COOLDOWN = 10000; // 10 seconds

// 3. DISTRESS KEYWORDS
const distressKeywords = [
    "help me",
    "help",
    "save me",
    "i am in danger",
    "i'm in danger",
    "im in danger",
    "someone is following me",
    "i need help",
    "emergency",
    "leave me alone",
    "call the police",
    "stop following me",
    "please help",
    "i am scared",
    "i'm scared",
    "im scared",
    "don't hurt me",
    "let me go",
    "get away from me"
];

// 4. SOS FUNCTIONALITY

async function activateEmergency(source) {
    const confirmed = confirm("Are you sure you want to activate emergency SOS?");

    if (!confirmed) {
        return;
    }

    const originalContent = sosButton.innerHTML;

    try {
        sosButton.disabled = true;
        sosButton.innerHTML = "ACTIVATING...";

        alert("SAFEHER AI EMERGENCY ACTIVATED!\nFetching your current location...");

        // Get the user's current GPS location
        const location = await new Promise((resolve) => {
            getLocation(resolve);
        });

        if (!location) {
            alert("Unable to get your location. Please allow location access and try again.");
            return;
        }

        // Send SOS data to Flask backend
        const response = await fetch("/api/sos", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                reason: source,
                latitude: location.latitude,
                longitude: location.longitude
            })
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "SOS request failed.");
        }

        alert(
            "Emergency recorded successfully!\n\n" +
            "Emergency ID: " + result.emergency_id + "\n" +
            "Contacts notified (simulated): " + result.contacts_notified + "\n" +
            "Notification status: " + result.notification_status
        );

        // Offer WhatsApp sharing
        const share = confirm("Would you like to share your emergency location through WhatsApp?");

        if (share) {
            const message =
                "I need help! My current location is: https://www.google.com/maps?q=" +
                location.latitude + "," + location.longitude;

            window.open(
                "https://wa.me/?text=" + encodeURIComponent(message),
                "_blank"
            );
        }

    } catch (error) {
        console.error("SOS Error:", error);
        alert("Could not activate SOS: " + error.message);

    } finally {
        sosButton.disabled = false;
        sosButton.innerHTML = originalContent;
    }
}

// Manual SOS button
if (sosButton) {
    sosButton.addEventListener("click", function () {
        activateEmergency("Manual SOS");
    });
}

// 5. GPS LOCATION FUNCTIONALITY
function getLocation(callback) {
    if (!navigator.geolocation) {
        alert("Geolocation is not supported by this browser.");
        callback(null);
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

            if (callback) callback(currentLocation);
        },
        function (error) {
            console.error("Location error:", error);
            alert("Unable to fetch location. You can still continue without GPS.");
            if (callback) callback(null);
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
    const latestResult = event.results[event.results.length - 1];

    const spokenText = latestResult[0].transcript
        .toLowerCase()
        .trim();

    const confidence = latestResult[0].confidence;

    console.log("Recognised speech:", spokenText);
    console.log("Speech confidence:", confidence);

    // Temporarily process all recognised speech
    detectDistress(spokenText);
};


    // Handle microphone errors
    recognition.onerror = function (event) {
        console.error("Speech recognition error:", event.error);
    if (
       event.error === "not-allowed" ||
       event.error === "service-not-allowed"
    ) {
       isListening = false;
       voiceButton.innerText = "Start voice monitoring";
       document.querySelector(".voice-status").innerHTML =
        '<span class="status-dot grey"></span> Microphone permission denied';
       alert("Please allow microphone access to use voice detection.");
}
        if (event.error === "no-speech") {
            console.log("No speech detected.");
        }
    };
    // Update listening status
    recognition.onend = function () {
    if (isListening) {
        try {
            recognition.start();
        } catch (error) {
            console.error("Voice restart error:", error);
        }
    }
};
}
// ========================================
// 8. DETECT DISTRESS KEYWORDS
// ========================================

function detectDistress(text) {
    const normalizedText = text.toLowerCase().replace(/[.,!?]/g, "").trim();

    const detectedKeyword = distressKeywords.find(keyword =>
        normalizedText.includes(keyword)
    );

    if (!detectedKeyword) {
        return;
    }

    // Prevent repeated alerts within 10 seconds
    const currentTime = Date.now();

    if (currentTime - lastDistressTime < DISTRESS_COOLDOWN) {
        return;
    }

    lastDistressTime = currentTime;

    stopVoiceMonitoring();

    alert(
        "POTENTIAL DISTRESS SIGNAL DETECTED!\n\n" +
        "Recognised speech: " + normalizedText +
        "\nDetected phrase: " + detectedKeyword +
        "\n\nPlease confirm whether you need emergency assistance."
    );

    activateEmergency("AI Voice Detection");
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
    voiceButton.innerText = "Start voice monitoring";

    document.querySelector(".voice-status").innerHTML =
        '<span class="status-dot grey"></span> Voice monitoring not started';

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
 // 11. EMERGENCY CONTACTS FUNCTIONALITY
 // ========================================

 const contactForm = document.getElementById("contactForm");
 const contactList = document.getElementById("contactList");
 const contactMessage = document.getElementById("contactMessage");

 // Display messages
 function showContactMessage(message, isError = false) {
     contactMessage.textContent = message;
     contactMessage.style.color = isError ? "red" : "green";
 }

 // Load saved contacts from Flask
 async function loadContacts() {
     try {
         const response = await fetch("/api/contacts");
         const result = await response.json();

         if (!response.ok || !result.success) {
             throw new Error(result.message || "Unable to load contacts.");
         }

         contactList.innerHTML = "";

         if (!result.contacts || result.contacts.length === 0) {
             contactList.textContent = "No emergency contacts added yet.";
             return;
         }

         result.contacts.forEach(contact => {
             const item = document.createElement("div");
             item.className = "saved-contact-item";

             const details = document.createElement("div");

             const name = document.createElement("strong");
             name.textContent = contact.name;

             const phone = document.createElement("p");
             phone.textContent = contact.phone;

             const relationship = document.createElement("small");
             relationship.textContent = contact.relationship || "Contact";

             details.append(name, phone, relationship);

             const deleteButton = document.createElement("button");
             deleteButton.type = "button";
             deleteButton.textContent = "Delete";
             deleteButton.className = "text-button";

             deleteButton.addEventListener("click", () => {
                 deleteContact(contact.id);
             });

             item.append(details, deleteButton);
             contactList.appendChild(item);
         });

     } catch (error) {
         console.error("Contact loading error:", error);
         contactList.textContent = "Unable to load contacts.";
     }
 }

 // Add a contact
 if (contactForm) {
     contactForm.addEventListener("submit", async function(event) {
         event.preventDefault();

         const contact = {
             name: document.getElementById("contactName").value.trim(),
             phone: document.getElementById("contactPhone").value.trim(),
             relationship: document.getElementById("contactRelationship").value.trim()
         };

         try {
             const response = await fetch("/api/contacts", {
                 method: "POST",
                 headers: {
                     "Content-Type": "application/json"
                 },
                 body: JSON.stringify(contact)
             });

             const result = await response.json();

             if (!response.ok || !result.success) {
                 throw new Error(result.message || "Unable to add contact.");
             }

             showContactMessage("Contact added successfully!");
             contactForm.reset();
             await loadContacts();

         } catch (error) {
             console.error("Add contact error:", error);
             showContactMessage(error.message, true);
         }
     });
 }

 // Delete a contact
 async function deleteContact(contactId) {
     if (!confirm("Are you sure you want to delete this contact?")) {
         return;
     }

     try {
         const response = await fetch(`/api/contacts/${contactId}`, {
             method: "DELETE"
         });

         const result = await response.json();

         if (!response.ok || !result.success) {
             throw new Error(result.message || "Unable to delete contact.");
         }

         showContactMessage("Contact deleted successfully!");
         await loadContacts();

     } catch (error) {
         console.error("Delete contact error:", error);
         showContactMessage(error.message, true);
     }
 }

 // Load contacts when dashboard opens
 if (contactList) {
     loadContacts();
 }

// ========================================
// SAFEHER AI - NEARBY ASSISTANCE
// ========================================

const findNearbyBtn = document.getElementById("findNearbyBtn");
const locationStatus = document.getElementById("locationStatus");
const nearbyCards = document.querySelectorAll(".nearby-card");

let nearbyUserLocation = null;

// GET USER LOCATION
function getNearbyLocation() {

    if (!navigator.geolocation) {
        locationStatus.textContent =
            "Geolocation is not supported by your browser.";
        return;
    }

    locationStatus.textContent = "Detecting your location...";

    navigator.geolocation.getCurrentPosition(

        function(position) {

            const latitude = position.coords.latitude;
            const longitude = position.coords.longitude;

            nearbyUserLocation = {
                latitude: latitude,
                longitude: longitude
            };

            locationStatus.textContent =
                "Location detected successfully! Choose a service below.";

            findNearbyBtn.textContent = "✓ Location Detected";

        },

        function(error) {

            if (error.code === error.PERMISSION_DENIED) {
                locationStatus.textContent =
                    "Location permission denied. Please allow location access.";
            } else if (error.code === error.POSITION_UNAVAILABLE) {
                locationStatus.textContent =
                    "Your location is currently unavailable.";
            } else {
                locationStatus.textContent =
                    "Location request timed out. Please try again.";
            }

        },

        {
            enableHighAccuracy: true,
            timeout: 15000,
            maximumAge: 0
        }

    );
}
// FIND NEARBY SERVICES
function openNearbyPlace(place) {

    if (!nearbyUserLocation) {
        locationStatus.textContent =
            "Please detect your location first.";
        return;
    }

    const { latitude, longitude } = nearbyUserLocation;

    const query = encodeURIComponent(
        place + " near " + latitude + "," + longitude
    );

    const mapsURL =
        "https://www.google.com/maps/search/?api=1&query=" + query;

    window.open(mapsURL, "_blank", "noopener,noreferrer");
}
// BUTTON EVENT
if (findNearbyBtn) {
    findNearbyBtn.addEventListener("click", getNearbyLocation);
}
// SERVICE BUTTON EVENTS
nearbyCards.forEach(function(card) {

    card.addEventListener("click", function() {

        const place = card.dataset.place;

        openNearbyPlace(place);

    });

});













document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('registrationForm');
    const fileUpload = document.getElementById('fileUpload');
    const photoInput = document.getElementById('photo');
    const imagePreview = document.getElementById('imagePreview');
    const locationStatus = document.getElementById('locationStatus');
    const locationText = document.getElementById('locationText');
    const captureLocationBtn = document.getElementById('captureLocationBtn');
    const latitudeInput = document.getElementById('latitude');
    const longitudeInput = document.getElementById('longitude');
    const latDisplay = document.getElementById('latDisplay');
    const lngDisplay = document.getElementById('lngDisplay');
    const deviceInfoInput = document.getElementById('deviceInfo');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const toast = document.getElementById('toast');
    const submitText = document.getElementById('submitText');
    const submitSpinner = document.getElementById('submitSpinner');

    deviceInfoInput.value = getDeviceInfo();

    captureLocationBtn.addEventListener('click', function() {
        captureLocation();
    });

    fileUpload.addEventListener('click', () => photoInput.click());

    photoInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            if (file.size > 5 * 1024 * 1024) {
                showToast('File size must be less than 5MB', 'error');
                return;
            }
            
            const reader = new FileReader();
            reader.onload = function(e) {
                imagePreview.src = e.target.result;
                imagePreview.style.display = 'block';
            };
            reader.readAsDataURL(file);
        }
    });

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        if (!validateForm()) return;

        submitText.textContent = 'Registering...';
        submitSpinner.style.display = 'inline-block';
        form.querySelector('button[type="submit"]').disabled = true;

        const formData = new FormData(form);

        try {
            const response = await fetch('/api/students', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                showToast('Registration successful!', 'success');
                setTimeout(() => {
                    window.location.href = `/profile.html?id=${data.id}`;
                }, 1500);
            } else {
                showToast(data.error || 'Registration failed', 'error');
                submitText.textContent = 'Register Now';
                submitSpinner.style.display = 'none';
                form.querySelector('button[type="submit"]').disabled = false;
            }
        } catch (error) {
            showToast('Network error. Please try again.', 'error');
            submitText.textContent = 'Register Now';
            submitSpinner.style.display = 'none';
            form.querySelector('button[type="submit"]').disabled = false;
        }
    });

    function captureLocation() {
        if (!navigator.geolocation) {
            updateLocationStatus('error', 'Geolocation not supported by your browser');
            return;
        }

        captureLocationBtn.disabled = true;
        captureLocationBtn.innerHTML = '<span class="spinner"></span> Capturing...';
        locationStatus.className = 'location-status pending';
        locationText.textContent = 'Capturing your location...';

        const options = {
            enableHighAccuracy: true,
            timeout: 15000,
            maximumAge: 0
        };

        navigator.geolocation.getCurrentPosition(
            (position) => {
                latitudeInput.value = position.coords.latitude;
                longitudeInput.value = position.coords.longitude;
                latDisplay.value = position.coords.latitude.toFixed(6);
                lngDisplay.value = position.coords.longitude.toFixed(6);
                
                updateLocationStatus('success', 'Home location captured successfully!');
                captureLocationBtn.innerHTML = '<span>✓</span> Location Captured';
                captureLocationBtn.classList.remove('btn-secondary');
                captureLocationBtn.classList.add('btn-success');
            },
            (error) => {
                let message = 'Failed to capture location';
                switch(error.code) {
                    case error.PERMISSION_DENIED:
                        message = 'Location permission denied. Please allow location access.';
                        break;
                    case error.POSITION_UNAVAILABLE:
                        message = 'Location information unavailable. Please try again.';
                        break;
                    case error.TIMEOUT:
                        message = 'Location request timed out. Please try again.';
                        break;
                }
                updateLocationStatus('error', message);
                captureLocationBtn.disabled = false;
                captureLocationBtn.innerHTML = '<span>📍</span> Capture My Location (I\'m at Home)';
            },
            options
        );
    }

    function updateLocationStatus(status, message) {
        locationStatus.className = 'location-status ' + status;
        locationText.textContent = message;
    }

    function validateForm() {
        const name = document.getElementById('name').value.trim();
        const mobile = document.getElementById('mobile').value.trim();
        const email = document.getElementById('email').value.trim();
        const dob = document.getElementById('dob').value.trim();

        if (!name || name.length < 2) {
            showToast('Please enter a valid name', 'error');
            return false;
        }

        if (!mobile || mobile.length < 7) {
            showToast('Please enter a valid mobile number', 'error');
            return false;
        }

        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!email || !emailRegex.test(email)) {
            showToast('Please enter a valid email address', 'error');
            return false;
        }

        if (!dob) {
            showToast('Please enter your date of birth', 'error');
            return false;
        }

        return true;
    }

    function getDeviceInfo() {
        const info = {
            userAgent: navigator.userAgent,
            platform: navigator.platform,
            language: navigator.language,
            screenWidth: screen.width,
            screenHeight: screen.height,
            timezone: Intl.DateTimeFormat().resolvedOptions().timeZone
        };
        return JSON.stringify(info);
    }

    function showToast(message, type = 'success') {
        toast.textContent = message;
        toast.className = 'toast ' + type;
        toast.style.display = 'block';
        
        setTimeout(() => {
            toast.style.display = 'none';
        }, 4000);
    }
});

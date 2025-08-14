document.addEventListener('DOMContentLoaded', () => {
    const authSection = document.querySelector('.auth-section');
    const appSection = document.querySelector('.app-section');
    const resultSection = document.querySelector('.result-section');
    const jobSelect = document.getElementById('job-description');
    const generateBtn = document.getElementById('generate-btn');
    const loginBtn = document.getElementById('login-btn');
    const signupBtn = document.getElementById('signup-btn');
    const downloadTxt = document.getElementById('download-txt');
    const downloadPdf = document.getElementById('download-pdf');
    const questionsContainer = document.getElementById('questions-container');
    
    let token = null;
    let jobDescriptions = {};

    // Fetch job descriptions
    fetch('/job_descriptions')
        .then(res => res.json())
        .then(data => {
            jobDescriptions = data;
            jobSelect.innerHTML = '<option value="">-- Select Role --</option>' + 
                Object.keys(data).map(job => 
                    `<option value="${job}">${job}</option>`
                ).join('');
        });

    // Authentication
    const authenticate = (endpoint) => {
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        
        fetch(endpoint, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        })
        .then(res => res.json())
        .then(data => {
            if (data.access_token) {
                token = data.access_token;
                authSection.style.display = 'none';
                appSection.style.display = 'block';
            } else {
                alert(data.detail || 'Authentication failed');
            }
        });
    };

    loginBtn.addEventListener('click', () => authenticate('/login'));
    signupBtn.addEventListener('click', () => authenticate('/signup'));

    // Generate questions
    generateBtn.addEventListener('click', () => {
        const resume = document.getElementById('resume').files[0];
        const jobRole = jobSelect.value;
        const numQuestions = document.getElementById('num-questions').value;
        
        if (!resume || !jobRole) {
            alert('Please upload resume and select job role');
            return;
        }

        const formData = new FormData();
        formData.append('resume', resume);
        formData.append('job_role', jobRole);
        formData.append('num_questions', numQuestions);

        fetch('/generate_questions', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            questionsContainer.textContent = data.questions;
            resultSection.style.display = 'block';
        });
    });

    // Download handlers
    downloadTxt.addEventListener('click', () => {
        const blob = new Blob([questionsContainer.textContent], {type: 'text/plain'});
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'interview_questions.txt';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
    });

    downloadPdf.addEventListener('click', () => {
        alert('PDF generation would require a server-side library. Currently implemented for TXT only.');
    });
});
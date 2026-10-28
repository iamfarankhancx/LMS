// Global state to track previous format
let previousQuizFormat = 'MCQ';

// Wait for the DOM window content to be fully loaded before running script logic
document.addEventListener('DOMContentLoaded', function () {
    // Log initialization message to browser console
    console.log('Institute LMS frontend script initialized successfully.');

    // Capture initial quiz format if selector exists
    const formatSelect = document.getElementById('quiz_format');
    if (formatSelect) {
        previousQuizFormat = formatSelect.value;
    }

    // Auto-dismiss alert notifications after 5 seconds timeout
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.transition = 'opacity 0.5s ease';
            alert.style.opacity = '0';
            setTimeout(function () {
                alert.remove();
            }, 500);
        }, 5000);
    });

    const statsContainer = document.getElementById('institute-stats');
    if (statsContainer) {
        fetchInstituteStats();
    }
});

// Asynchronous function to fetch system metrics from REST API endpoint '/api/stats'
async function fetchInstituteStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();

        const deptElem = document.getElementById('stat-departments');
        if (deptElem) deptElem.textContent = data.departments || 0;

        const courseElem = document.getElementById('stat-courses');
        if (courseElem) courseElem.textContent = data.courses || 0;

        const matElem = document.getElementById('stat-materials');
        if (matElem) matElem.textContent = data.materials || 0;

        const quizElem = document.getElementById('stat-quizzes');
        if (quizElem) quizElem.textContent = data.quizzes || 0;
    } catch (error) {
        console.error('Error fetching institute statistics:', error);
    }
}

// Function dynamically called by Admin Quiz Generator form to add a new question block matching the current quiz format
function addQuestionBlock() {
    const container = document.getElementById('questions-container');
    if (!container) return;

    const formatSelect = document.getElementById('quiz_format');
    const format = formatSelect ? formatSelect.value : 'MCQ';

    const card = document.createElement('div');
    card.className = 'card shadow-sm border border-light rounded-3 question-card mb-4';

    if (format === 'MCQ') {
        card.innerHTML = `
            <!-- Card Header -->
            <div class="card-header bg-light py-3 px-4 d-flex justify-content-between align-items-center flex-wrap gap-2">
                <h5 class="fw-bold text-navy mb-0"><i class="fas fa-question-circle text-primary me-2"></i>Question <span class="q-number"></span></h5>
                <button type="button" class="btn btn-outline-danger btn-sm px-2.5" onclick="removeQuestionBlock(this)" style="border-radius: var(--radius-sm);">
                    <i class="fas fa-trash-alt me-1"></i>Remove
                </button>
            </div>
            
            <!-- Card Body -->
            <div class="card-body p-4">
                <!-- Question Text -->
                <div class="form-group mb-3">
                    <label class="form-label fw-semibold text-navy">Question Statement</label>
                    <input type="text" name="question_placeholder" class="form-control px-3 py-2" placeholder="Enter question statement..." required style="border-radius: var(--radius-sm);">
                </div>

                <!-- MCQ Options Container -->
                <div class="mcq-options-container">
                    <div class="row g-3 mb-3">
                        <div class="col-md-6">
                            <label class="form-label text-muted small fw-bold">Option A</label>
                            <input type="text" name="opt_a_placeholder" class="form-control px-3 py-2 mcq-option-input" placeholder="Choice A" required style="border-radius: var(--radius-sm);">
                        </div>
                        <div class="col-md-6">
                            <label class="form-label text-muted small fw-bold">Option B</label>
                            <input type="text" name="opt_b_placeholder" class="form-control px-3 py-2 mcq-option-input" placeholder="Choice B" required style="border-radius: var(--radius-sm);">
                        </div>
                        <div class="col-md-6">
                            <label class="form-label text-muted small fw-bold">Option C</label>
                            <input type="text" name="opt_c_placeholder" class="form-control px-3 py-2 mcq-option-input" placeholder="Choice C" required style="border-radius: var(--radius-sm);">
                        </div>
                        <div class="col-md-6">
                            <label class="form-label text-muted small fw-bold">Option D</label>
                            <input type="text" name="opt_d_placeholder" class="form-control px-3 py-2 mcq-option-input" placeholder="Choice D" required style="border-radius: var(--radius-sm);">
                        </div>
                    </div>
                    <div class="form-group mb-0">
                        <label class="form-label fw-semibold text-navy">Correct Option</label>
                        <select name="correct_placeholder" class="form-select px-3 py-2 mcq-correct-input" data-name="correct_placeholder" style="border-radius: var(--radius-sm);">
                            <option value="A">Option A</option>
                            <option value="B">Option B</option>
                            <option value="C">Option C</option>
                            <option value="D">Option D</option>
                        </select>
                    </div>
                </div>
            </div>
        `;
    } else {
        card.innerHTML = `
            <!-- Card Header -->
            <div class="card-header bg-light py-3 px-4 d-flex justify-content-between align-items-center flex-wrap gap-2">
                <h5 class="fw-bold text-navy mb-0"><i class="fas fa-keyboard text-primary me-2"></i>Question <span class="q-number"></span></h5>
                <button type="button" class="btn btn-outline-danger btn-sm px-2.5" onclick="removeQuestionBlock(this)" style="border-radius: var(--radius-sm);">
                    <i class="fas fa-trash-alt me-1"></i>Remove
                </button>
            </div>
            
            <!-- Card Body -->
            <div class="card-body p-4">
                <!-- Question Text -->
                <div class="form-group mb-3">
                    <label class="form-label fw-semibold text-navy">Question Statement</label>
                    <input type="text" name="question_placeholder" class="form-control px-3 py-2" placeholder="Enter short question statement..." required style="border-radius: var(--radius-sm);">
                </div>

                <!-- Correct Answer Text -->
                <div class="form-group mb-0">
                    <label class="form-label fw-semibold text-navy">Correct Answer Text</label>
                    <input type="text" name="opt_a_placeholder" class="form-control px-3 py-2" placeholder="e.g. python or print()" required style="border-radius: var(--radius-sm);">
                    
                    <!-- Hidden values to satisfy database constraints -->
                    <input type="hidden" name="opt_b_placeholder" value="">
                    <input type="hidden" name="opt_c_placeholder" value="">
                    <input type="hidden" name="opt_d_placeholder" value="">
                    <input type="hidden" name="correct_placeholder" value="S">
                </div>
            </div>
        `;
    }

    container.appendChild(card);
    reindexQuestions();
}

// Function to re-index all question cards in the container to maintain sequential numbering and input names
function reindexQuestions() {
    const container = document.getElementById('questions-container');
    if (!container) return;

    const cards = container.querySelectorAll('.question-card');
    cards.forEach(function (card, index) {
        const qNum = index + 1;

        // Update card header title
        const header = card.querySelector('.q-number');
        if (header) header.textContent = qNum;

        // Update input element names and data-name attributes
        const inputs = card.querySelectorAll('input, select');
        inputs.forEach(function (input) {
            let nameAttr = input.name || input.getAttribute('data-name') || '';
            let newName = '';
            
            if (nameAttr.startsWith('question_') || nameAttr.startsWith('type_') || nameAttr.startsWith('opt_a_') || nameAttr.startsWith('opt_b_') || nameAttr.startsWith('opt_c_') || nameAttr.startsWith('opt_d_') || nameAttr.startsWith('correct_')) {
                const prefix = nameAttr.split('_').slice(0, -1).join('_') + '_';
                newName = prefix + qNum;
            } else if (nameAttr.includes('placeholder')) {
                newName = nameAttr.replace('placeholder', qNum);
            }

            if (newName) {
                if (input.name !== undefined) {
                    input.name = newName;
                }
                input.setAttribute('data-name', newName);
            }
        });
    });
}

// Helper function to safely remove a question block and re-index the remaining blocks
function removeQuestionBlock(button) {
    const container = document.getElementById('questions-container');
    if (!container) return;
    const cards = container.querySelectorAll('.question-card');
    if (cards.length <= 1) {
        alert('You must have at least 1 question in the quiz.');
        return;
    }
    const card = button.closest('.question-card');
    if (card) {
        card.remove();
        reindexQuestions();
    }
}

// Function called when the quiz-level format is toggled
function toggleQuizFormat(format) {
    const container = document.getElementById('questions-container');
    if (!container) return;

    // Ask for user confirmation to prevent accidental loss of written work
    if (!confirm("Changing the quiz format will reset your current questions list. Do you want to proceed?")) {
        const formatSelect = document.getElementById('quiz_format');
        if (formatSelect) formatSelect.value = previousQuizFormat;
        return;
    }

    previousQuizFormat = format;
    container.innerHTML = '';

    if (format === 'MCQ') {
        // Add 1 MCQ card by default
        addQuestionBlock();
    } else {
        // Add 10 Short Answer cards by default
        for (let i = 0; i < 10; i++) {
            addQuestionBlock();
        }
    }
}

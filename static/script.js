document.addEventListener('DOMContentLoaded', () => {
    const processButton = document.getElementById('process-button');
    const legalTextInput = document.getElementById('legal-text-input');
    const resultsContainer = document.getElementById('results-container');
    const loadingSpinner = document.getElementById('loading-spinner');

    processButton.addEventListener('click', async () => {
        const text = legalTextInput.value;

        if (!text.trim()) {
            alert('Please paste some text into the box.');
            return;
        }

        // Show spinner and clear previous results
        loadingSpinner.classList.remove('hidden');
        resultsContainer.innerHTML = '';

        try {
            const response = await fetch('/api/demystify', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text }),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Something went wrong on the server.');
            }

            const data = await response.json();
            displayResults(data);

        } catch (error) {
            resultsContainer.innerHTML = `<p style="color: red;">Error: ${error.message}</p>`;
        } finally {
            // Hide spinner
            loadingSpinner.classList.add('hidden');
        }
    });

    function displayResults(data) {
        let html = '<h3>✨ Key Information Extracted</h3>';
        
        // Display Key Entities
        if (data.key_entities && Object.keys(data.key_entities).length > 0) {
            html += '<div class="entities-grid">';
            for (const [label, values] of Object.entries(data.key_entities)) {
                html += `
                    <div class="entity-card">
                        <span class="label">${label.replace("_", " ")}</span>
                        <span class="value">${values.join(', ')}</span>
                    </div>
                `;
            }
            html += '</div>';
        } else {
            html += '<p>No key entities were automatically extracted.</p>';
        }

        // Display Simplified Summary
        html += '<h3 style="margin-top: 2rem;">📜 Simplified Summary</h3>';
        if (data.simplified_summary_html) {
            html += `<div class="simplified-summary">${data.simplified_summary_html}</div>`;
        } else {
            html += '<p>Could not generate a summary.</p>';
        }

        resultsContainer.innerHTML = html;
    }
});
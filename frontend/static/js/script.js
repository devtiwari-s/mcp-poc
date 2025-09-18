// Wait for the entire HTML document to be loaded before running the script
document.addEventListener('DOMContentLoaded', () => {

    // Get references to the essential HTML elements
    const chatForm = document.getElementById('chat-form');
    const messageInput = document.getElementById('message-input');
    const chatWindow = document.getElementById('chat-window');

    // Add an event listener to the form for when the user submits a message
    chatForm.addEventListener('submit', async (event) => {
        // Prevent the default form submission behavior (which reloads the page)
        event.preventDefault();

        // Get the user's message, trimming any whitespace
        const userMessage = messageInput.value.trim();

        // If the message is empty, do nothing
        if (!userMessage) return;

        // Display the user's message in the chat window
        displayMessage(userMessage, 'user');
        
        // Clear the input field for the next message
        messageInput.value = '';

        // Send the user's message to the server and get the bot's reply
        await sendMessageToServer(userMessage);
    });

    /**
     * Creates a new message div and appends it to the chat window.
     * @param {string} message - The text content of the message.
     * @param {string} sender - The sender of the message ('user' or 'bot').
     */
    function displayMessage(message, sender) {
        const messageElement = document.createElement('div');
        messageElement.classList.add('message', `${sender}-message`);
        messageElement.textContent = message;
        chatWindow.appendChild(messageElement);

        // Automatically scroll to the bottom of the chat window
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    /**
     * Sends the user's message to the backend server and displays the bot's response.
     * @param {string} message - The user's message to send.
     */
    async function sendMessageToServer(message) {
        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message }),
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            const data = await response.json();
            // Display the bot's reply received from the server
            displayMessage(data.reply, 'bot');

        } catch (error) {
            console.error('Error:', error);
            displayMessage('Sorry, something went wrong. Please try again.', 'bot');
        }
    }
});
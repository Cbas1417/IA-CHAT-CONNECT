document.addEventListener('DOMContentLoaded', () => {
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const chatMessages = document.getElementById('chat-messages');

    // Función para añadir mensaje al DOM
    function addMessage(text, sender) {
        const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', sender);

        let content = text;
        if (sender === 'ai') {
            content = marked.parse(text);
        }

        messageDiv.innerHTML = `
            <div class="message-content">${content}</div>
            <span class="message-time">${time}</span>
        `;

        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Función para mostrar indicador de escritura
    function showTypingIndicator() {
        const indicator = document.createElement('div');
        indicator.id = 'typing-indicator';
        indicator.className = 'message ai';
        indicator.innerHTML = `
            <div class="message-content typing">IA está pensando...</div>
        `;
        chatMessages.appendChild(indicator);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return indicator;
    }

    // Manejar envío del formulario
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const message = userInput.value.trim();

        if (message === '') return;

        // Añadir mensaje del usuario
        addMessage(message, 'user');
        userInput.value = '';

        // Mostrar indicador de carga
        const indicator = showTypingIndicator();

        try {
            const response = await fetch('http://127.0.0.1:5000/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: message })
            });

            const data = await response.json();

            // Eliminar indicador y añadir respuesta
            indicator.remove();
            if (data.status === 'success') {
                addMessage(data.response, 'ai');
            } else {
                addMessage(data.message || 'Lo siento, hubo un error procesando tu solicitud.', 'ai');
            }
        } catch (error) {
            indicator.remove();
            console.error('Error:', error);
            addMessage('No puedo conectar con el servidor de IA por el momento.', 'ai');
        }
    });
});

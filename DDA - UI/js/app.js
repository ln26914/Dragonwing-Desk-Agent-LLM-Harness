// Variable Declarations
let submittedPrompt = "";
let selectedFile = null;
let previewUrl = null;
const maxPromptLength = 1024;
const HARNESS_PATH = "/api/prompt"; // Path to harness

const promptForm = document.getElementById("prompt-form");
const promptInput = document.getElementById("prompt-input");
const promptFeedback = document.getElementById("prompt-feedback");
const uploadButton = document.getElementById("upload-button");
const fileInput = document.getElementById("file-input");
const uploadFileName = document.getElementById("upload-file-name");
const uploadPreview = document.getElementById("upload-preview");
const uploadPreviewFeedback = document.getElementById("upload-preview-feedback");

// Error handling
if (!(promptForm instanceof HTMLFormElement)) {
    throw new Error("Prompt form was not found.");
}

if (!(promptInput instanceof HTMLInputElement)) {
    throw new Error("Prompt input was not found.");
}

if (!(promptFeedback instanceof HTMLElement)) {
    throw new Error("Prompt feedback element was not found.");
}

if (!(uploadButton instanceof HTMLButtonElement)) {
    throw new Error("Upload button was not found.");
}

if (!(fileInput instanceof HTMLInputElement) || fileInput.type !== "file") {
    throw new Error("File input was not found.");
}

if (!(uploadFileName instanceof HTMLElement)) {
    throw new Error("Upload filename element was not found.");
}

if (!(uploadPreview instanceof HTMLImageElement)) {
    throw new Error("Upload preview element was not found.");
}

if (!(uploadPreviewFeedback instanceof HTMLElement)) {
    throw new Error("Upload preview feedback element was not found.");
}

// Upload Button
// Listen for click
uploadButton.addEventListener("click", () => {
    fileInput.click();
});
// Change the file that's being uploaded
fileInput.addEventListener("change", () => {
    // See what's in the file input. If nothing, return
    const file = fileInput.files?.[0];
    if (!file) {
        return;
    }

    // Select the file in the input
    selectedFile = file;
    uploadFileName.textContent = `Selected file: ${file.name}`;

    // Remove the previous preview before choosing a new one
    if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
        previewUrl = null;
    }

    uploadPreview.hidden = true;
    uploadPreview.removeAttribute("src");

    // Check if the selected file is an image
    if (!file.type.startsWith("image/")) {
        uploadPreviewFeedback.textContent = "Preview is available for image files only.";
        fileInput.value = "";
        return;
    }

    // Create a local URL for the image preview
    previewUrl = URL.createObjectURL(file);
    uploadPreview.src = previewUrl;
    uploadPreview.hidden = false;
    uploadPreviewFeedback.textContent = "";
    fileInput.value = "";
});

// Show an error if the selected image cannot be previewed
uploadPreview.addEventListener("error", () => {
    uploadPreview.hidden = true;
    uploadPreviewFeedback.textContent = "This image could not be previewed.";
});

// Submit Button
promptForm.addEventListener("submit", async (event) => {
    // Keep the browser from submitting and reloading the page
    event.preventDefault();

    const prompt = promptInput.value;

    // Check if the prompt is empty
    if (prompt.trim().length === 0) {
        promptFeedback.textContent = "Enter a prompt before submitting.";
        promptInput.focus();
        return;
    }

    // Check if the prompt is longer than the allowed limit
    if (prompt.length > maxPromptLength) {
        promptFeedback.textContent = `Prompt must be ${maxPromptLength} characters or fewer.`;
        promptInput.focus();
        return;
    }

    // Save the prompt before sending it to the harness
    submittedPrompt = prompt;

    // Send the prompt to the harness
    try {
        const response = await fetch(HARNESS_PATH, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ prompt: submittedPrompt }),
        });

        if (!response.ok) {
            throw new Error(`Request failed: ${response.status}`);
        }

        const result = await response.json();
        if (typeof result.message !== "string") {
            throw new Error("The harness response did not include a message.");
        }

        // Clear the input after the harness accepts the prompt
        promptInput.value = "";
        promptFeedback.textContent = result.message;
    } catch (error) {
        // Show an error and keep the prompt in the input if sending fails
        console.error("Could not send prompt:", error);
        promptFeedback.textContent = "Could not send the prompt. Please try again.";
    }
});
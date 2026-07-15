const fileInput = document.getElementById("csvFile");
const resultFileNameInput = document.getElementById("resultFileName");
const uploadBtn = document.getElementById("uploadBtn");
const statusEl = document.getElementById("status");

function setStatus(message, type = "") { //This function sets the status message and applies a CSS class based on the type of message (e.g., success, error).
  statusEl.className = `status ${type}`.trim(); // Apply the CSS class based on the type of message.
  statusEl.textContent = message; // Set the text content of the status element to the provided message.
}

function triggerDownload(blob, filename) {
// This function creates a temporary link to trigger the download of a file represented by a Blob object.

  const url = URL.createObjectURL(blob);// Create a temporary URL for the Blob object.
  const link = document.createElement("a"); // Create a new anchor element to serve as the download link.
  link.href = url; // Set the href attribute of the link to the temporary URL.
  link.download = filename; // Set the download attribute of the link to specify the desired filename for the downloaded file.
  document.body.appendChild(link); // Append the link to the document body so that it can be clicked programmatically.
  link.click(); // Programmatically trigger a click event on the link to initiate the download.
  link.remove(); // Remove the link from the document after the download has been triggered to clean up the DOM.
  URL.revokeObjectURL(url); // Revoke the temporary URL to free up memory and resources associated with it.
}

function normalizeCsvFilename(rawValue) { // This function normalizes the filename for the CSV file to ensure it has a .csv extension.
  const base = (rawValue || "").trim() || "predictions"; // If the raw value is empty or consists only of whitespace, default to "predictions" as the base filename.
  return base.toLowerCase().endsWith(".csv") ? base : `${base}.csv`; // If the base filename already ends with ".csv", return it as is; otherwise, append ".csv" to the base filename.
}
//Equivalent code without using the ternary operator:
// function normalizeCsvFilename(rawValue) {
//   let base = rawValue || "";

//   base = base.trim();

//   if (!base) {
//     base = "predictions";
//   }

//   if (base.toLowerCase().endsWith(".csv")) {
//     return base;
//   }

//   return `${base}.csv`;
// }


uploadBtn.addEventListener("click", async () => { // This event listener is triggered when the upload button is clicked. It handles the file upload and prediction generation process.
  const file = fileInput.files[0]; // Get the first file selected by the user from the file input element.
  const downloadFileName = normalizeCsvFilename(resultFileNameInput.value);// Normalize the filename for the downloaded predictions file based on the user's input in the resultFileName input field.

  if (!file) {
    setStatus("Please choose a CSV file first.", "error");
    return;
  }

  uploadBtn.disabled = true; // Disable the upload button to prevent multiple submissions while the file is being uploaded and processed.
  setStatus("Uploading file and generating predictions..."); // Update the status message to inform the user that the file is being uploaded and predictions are being generated.

  try {
    const formData = new FormData(); // Create a new FormData object to hold the file data for the POST request.
    formData.append("file", file); // Append the selected file to the FormData object with the key "file".

    const response = await fetch("/predict_file", { // Send a POST request to the "/predict_file" endpoint with the FormData containing the file.
      method: "POST", // Specify the HTTP method as POST.
      body: formData, // Set the body of the request to the FormData object containing the file.
    });

    if (!response.ok) {  // Check if the response status indicates a failure (not in the range of 200-299).
      let detail = `Request failed with status ${response.status}`; // Initialize a fallback error message with the response status code.
      try { // Attempt to parse the response body as JSON to extract a more detailed error message.
        const data = await response.json(); // Parse the response body as JSON to extract additional error details.
        if (data?.detail) { // Check if the parsed JSON contains a "detail" property.
          detail = data.detail; // If the "detail" property exists, use it as the error message instead of the fallback message.
        }
      } catch {
        // Keep fallback detail when JSON body is unavailable.
      }
      throw new Error(detail); // Throw a new error with the detailed message, which will be caught in the catch block below.
    }

    const blob = await response.blob(); // Convert the response to a Blob object for file download.
    triggerDownload(blob, downloadFileName); // Call the triggerDownload function to initiate the download of the predictions file with the specified filename.
    setStatus(`Success. ${downloadFileName} downloaded.`, "success"); // Update the status message to indicate a successful download and apply the "success" CSS class.
  } catch (error) { // Catch any errors that occur during the file upload or prediction generation process.
    setStatus(error.message || "Something went wrong while uploading the file.", "error"); // Update the status message to indicate an error and apply the "error" CSS class. If the error object has a message property, use it; otherwise, use a generic error message.
  } finally { // The finally block is executed regardless of whether the try block succeeded or an error was caught. It ensures that the upload button is re-enabled after the process is complete.
    uploadBtn.disabled = false; // Re-enable the upload button to allow the user to initiate another upload if desired.
  }
});

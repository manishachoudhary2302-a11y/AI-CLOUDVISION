const imageInput = document.getElementById("imageInput");
const previewImage = document.getElementById("previewImage");
const previewDetails = document.getElementById("previewDetails");

if (imageInput) {
    imageInput.addEventListener("change", function () {

        const file = this.files[0];

        if (!file) {
            return;
        }

        // Check image format
        if (!file.type.startsWith("image/")) {
            alert("Please select a valid image file.");
            imageInput.value = "";
            return;
        }

        // Create image preview URL
        const imageURL = URL.createObjectURL(file);

        // Display image preview
        if (previewImage) {
            previewImage.src = imageURL;
            previewImage.style.display = "block";

            previewImage.onload = function () {

                if (previewDetails) {
                    previewDetails.innerHTML = `
                        <p><strong>Dimensions:</strong> ${this.naturalWidth} × ${this.naturalHeight}</p>
                        <p><strong>File Size:</strong> ${(file.size / 1024).toFixed(2)} KB</p>
                        <p><strong>File Name:</strong> ${file.name}</p>
                        <p><strong>File Type:</strong> ${file.type}</p>
                    `;
                }
            };
        }
    });
}
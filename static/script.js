// -------------------- MODAL FUNCTIONS --------------------
function openModal(id) { document.getElementById(id).style.display = "block"; }
function closeModal(id) { document.getElementById(id).style.display = "none"; }

// -------------------- CAMERA --------------------
const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const cameraPreview = document.getElementById("cameraPreview");
let cameraCaptured = false;

// Start camera
navigator.mediaDevices.getUserMedia({ video: true })
.then(stream => { video.srcObject = stream; })
.catch(err => { console.log("Camera error:", err); });

// Capture camera image 
function captureCameraImage() {
    if(cameraCaptured || video.videoWidth===0) return;

    const ctx = canvas.getContext("2d");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);

    canvas.toBlob(function(blob){
        const formData = new FormData();
        formData.append("image", blob, "capture.jpg");

        fetch("/capture", { method:"POST", body:formData })
        .then(res => res.json())
        .then(data => {
            if(data.image_path){
                cameraCaptured = true;
                cameraPreview.src = data.image_path + "?t=" + new Date().getTime();
                document.getElementById("cameraRisk").innerText = data.risk_percent;
                document.getElementById("cameraCategory").innerText = data.risk_category;
                document.getElementById("cameraDetails").innerText = data.details_percent;
                document.getElementById("cameraShortDetails").innerText = data.short_details;
            }
        });
    }, "image/jpeg");
}
setInterval(captureCameraImage, 5000);

// Retake camera
function retakeCamera(){
    fetch("/retake",{ method:"POST" })
    .then(res => res.json())
    .then(data => {
        cameraPreview.src = "";
        document.getElementById("cameraRisk").innerText = "0";
        document.getElementById("cameraCategory").innerText = "Low";
        document.getElementById("cameraDetails").innerText = "0";
        document.getElementById("cameraShortDetails").innerText = "-";
        cameraCaptured = false;
    });
}

// -------------------- MANUAL INPUT --------------------
document.getElementById("manualForm").addEventListener("submit", function(e){
    e.preventDefault();
    const formData = new FormData(this);
    const obj = {};
    formData.forEach((v,k)=>obj[k]=v);

    fetch("/manual_input",{
        method:"POST",
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify(obj)
    })
    .then(res=>res.json())
    .then(data=>{
        document.getElementById("manualRisk").innerText = data.risk_percent;
        document.getElementById("manualCategory").innerText = data.risk_category;
        document.getElementById("manualDetails").innerText = data.details_percent;
        document.getElementById("manualShortDetails").innerText = data.short_details;
    });
});

// -------------------- FILE UPLOAD --------------------
function processFile(){
    const fileInput = document.getElementById("reportFile");
    if(fileInput.files.length === 0){ alert("Select a file first"); return; }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    fetch("/upload_file", { method:"POST", body:formData })
    .then(res => res.json())
    .then(data => {
        document.getElementById("fileRisk").innerText = data.risk_percent;
        document.getElementById("fileCategory").innerText = data.risk_category;
        document.getElementById("fileDetails").innerText = data.details_percent;
        document.getElementById("fileShortDetails").innerText = data.short_details;
    });
}
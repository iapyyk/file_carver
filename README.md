# file_carver

## Description
A script to extract a jpg file split into parts and hidden inside two other jpgs files.

## Usage

<div class="code-block">
  <button onclick="copyToClipboard('command1')"</button>
  <pre id="command1"><code>$ python file_carving_script.py image1.jpg image2.jpg -o output.jpg</code></pre>
</div>

<script>
function copyToClipboard(id) {
  const text = document.getElementById(id).textContent;
  navigator.clipboard.writeText(text);
}
</script>
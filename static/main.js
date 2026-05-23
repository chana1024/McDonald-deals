document.addEventListener('DOMContentLoaded', () => {
    const serverCmdInput = document.getElementById('serverCmd');
    const tokenInput = document.getElementById('token');
    const scheduleTimeInput = document.getElementById('scheduleTime');
    const saveConfigBtn = document.getElementById('saveConfigBtn');
    const claimBtn = document.getElementById('claimBtn');
    const terminal = document.getElementById('terminal');

    // Load initial config
    fetch('/api/config')
        .then(res => res.json())
        .then(data => {
            if(data.server_cmd) serverCmdInput.value = data.server_cmd;
            if(data.token) tokenInput.value = data.token;
            if(data.schedule_time) scheduleTimeInput.value = data.schedule_time;
        });

    // Save Config
    saveConfigBtn.addEventListener('click', () => {
        saveConfigBtn.disabled = true;
        saveConfigBtn.textContent = "Saving...";

        fetch('/api/config', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                server_cmd: serverCmdInput.value,
                token: tokenInput.value,
                schedule_time: scheduleTimeInput.value
            })
        }).then(res => res.json())
        .then(() => {
            saveConfigBtn.textContent = "Saved Successfully!";
            setTimeout(() => {
                saveConfigBtn.disabled = false;
                saveConfigBtn.textContent = "Save Configuration";
            }, 2000);
            fetchLogs();
        });
    });

    // Manual Claim
    claimBtn.addEventListener('click', () => {
        if(!tokenInput.value) {
            alert("Please save your MCP Token first!");
            return;
        }

        claimBtn.disabled = true;
        claimBtn.textContent = "Processing Claim...";

        fetch('/api/claim', { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                claimBtn.disabled = false;
                claimBtn.textContent = "Claim Coupons Now";
                fetchLogs();
            })
            .catch(err => {
                claimBtn.disabled = false;
                claimBtn.textContent = "Claim Coupons Now";
                console.error(err);
            });
        
        // Optimistically fetch logs sooner
        setTimeout(fetchLogs, 500);
    });

    // Fetch Logs Periodically
    function fetchLogs() {
        fetch('/api/logs')
            .then(res => res.json())
            .then(data => {
                terminal.innerHTML = '';
                data.logs.forEach(log => {
                    const p = document.createElement('p');
                    p.textContent = log;
                    terminal.appendChild(p);
                });
                terminal.scrollTop = terminal.scrollHeight;
            });
    }

    // Auto-refresh logs every 3 seconds
    setInterval(fetchLogs, 3000);
    fetchLogs();
});

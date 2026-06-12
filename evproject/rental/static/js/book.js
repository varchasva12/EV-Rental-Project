document.addEventListener("DOMContentLoaded", function () {
    const calcBtn = document.getElementById("calcBtn");
    const logoutBtn = document.getElementById("logoutBtn");

    calcBtn.addEventListener("click", function () {
        let distance = document.getElementById("distance").value;
        if (!distance || distance <= 0) return;

        let rate = 5;
        let total = distance * rate;

        document.getElementById("fareBox").innerHTML = `
        <p>Distance: ${distance} km</p>
        <p>Rate: ₹${rate}/km</p>
        <h3>Total Fare: ₹${total}</h3>
        <button class="btn" id="confirmBtn">Confirm Ride</button>
        `;

        document.getElementById("confirmBtn").addEventListener("click", function () {
            const email = localStorage.getItem("email");
            let rides = JSON.parse(localStorage.getItem("rides_" + email)) || [];

            rides.push({
                vehicle: "EV Scooty",
                distance: distance,
                fare: total,
                date: new Date().toLocaleString()
            });

            localStorage.setItem("rides_" + email, JSON.stringify(rides));

            document.getElementById("fareBox").innerHTML = `
                <div class="success-box">
                    <h3>✅ Ride Booked Successfully</h3>
                    <p>Your EV Scooty is ready to ride.</p>
                    <button class="btn" onclick="location.href='/dashboard/'">
                        Go to Dashboard
                    </button>
                </div>
            `;
        });
    });

    logoutBtn.addEventListener("click", function () {
      
        window.location.href = "/login/";
    });

});
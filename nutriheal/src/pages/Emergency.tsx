function Emergency() {

  const sendAlert = () => {
    alert("🚨 Emergency alert sent to contacts and nearby hospitals!");
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-4">

      <h1 className="text-4xl font-bold mb-6 text-red-500">
        Emergency SOS
      </h1>

      <button
        onClick={sendAlert}
        className="bg-red-600 hover:bg-red-700 text-white px-10 py-5 rounded-full text-xl"
      >
        🚨 SEND SOS
      </button>

      <p className="mt-4 text-gray-300">
        Sends your location to emergency contacts
      </p>

    </div>
  );
}

export default Emergency;
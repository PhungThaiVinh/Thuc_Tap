fetch("http://127.0.0.1:8001/chat-ingestion/")
  .then(response => response.json())
  .then(data => {
      console.log(data);
  })
  .catch(error => {
      console.error(error);
  });
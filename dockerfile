FROM python:3.10-slim

WORKDIR /app

COPY . .

CMD ["python", "src/node/raft_node.py"]

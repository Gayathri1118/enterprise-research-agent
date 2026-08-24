enterprise-research-agent/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── api/
│   │   ├── services/
│   │   └── core/
│   │
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.jsx
│   └── package.json
│
├── data/
│   └── research.db
│
├── docs/
│   └── architecture.md
│
├── README.md
└── .gitignore



CORE DB ENTITIES

ResearchProject
      │
      ├── ResearchQuestion
      │
      ├── SubQuestion
      │
      ├── Source
      │
      ├── Finding
      │
      ├── Evidence
      │
      ├── Contradiction
      │
      └── Conclusion
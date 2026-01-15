# Pipeline orientado a eventos -  Google Cloud Platform 

Este projeto demonstra a construção de um pipeline de dados moderno, orientado a eventos, utilizando serviços gerenciados do Google Cloud Platform (GCP). 
O fluxo simula um cenário real de ETL completo com dados de marketing digital.

Obs: Uma única adaptação foi feita na etapa de extração dos dados, que no projeto simulado esta sendo feito diretamente do Google Drive, e não diretamente das plataformas, por conta dos acessos e etc.

---

## Objetivo do Projeto

Construir um pipeline que:

- Ingesta dados de múltiplas fontes
- Reaja automaticamente a eventos de atualização
- Garanta qualidade e padronização dos dados
- Entregue dados consolidados prontos para análise
- Evite acoplamento rígido e dependência de agendamentos manuais

Este projeto foi desenvolvido com foco em boas práticas de engenharia de dados e pode ser facilmente adaptado para ambientes produtivos.

---

## Arquitetura Geral

<img width="956" height="564" alt="image" src="https://github.com/user-attachments/assets/a419dc17-ed18-4da2-8f4a-3598bead3185" />


Cloud Scheduler  
→ Cloud Run (Drive to GCS)  
→ Eventarc (Cloud Storage – Object Finalized)  
→ Cloud Run (GCS to BigQuery RAW)  
→ Eventarc (BigQuery Audit Logs)  
→ Cloud Run (Dataform Runner)  
→ Dataform (Stage → Mart)

---

## Tecnologias Utilizadas

- Cloud Run – serviços serverless para ingestão e orquestração
- Cloud Scheduler – disparo inicial controlado
- Eventarc – gatilhos baseados em eventos de GCS e BigQuery
- Cloud Storage – camada intermediária de arquivos
- BigQuery – armazenamento analítico
- Dataform – transformação, modelagem e versionamento SQL
- Git e GitHub – versionamento e portfólio

---

## Estrutura do Repositório

data-pipeline-gcp/
├─ cloud-run/
│  ├─ drive-to-gcs/
│  │  ├─ main.py
│  │  └─ requirements.txt
│  ├─ gcs-to-gbq/
│  │  ├─ main.py
│  │  └─ requirements.txt
│  └─ dataform-runner/
│     ├─ main.py
│     └─ requirements.txt
├─ dataform/
│  ├─ dataform.json
│  └─ definitions/
│     ├─ stage/
│     │  ├─ stage_ads.sqlx
│     │  └─ stage_campanhas.sqlx
│     └─ mart/
│        └─ mart_marketing_performance.sqlx
└─ README.md

---

## Camadas de Dados

### RAW
Camada de ingestão sem transformação, preservando o formato original dos dados.
Tabelas:
- raw_ads
- raw_campanhas

---

### STAGE
Camada de tratamento e qualidade de dados, responsável por:
- Padronização de campos (UPPER, TRIM)
- Conversões seguras de tipos (SAFE_CAST)
- Remoção de duplicidades
- Aplicação de regras básicas de validação de negócio

Tabelas:
- stage_ads
- stage_campanhas

---

### MART
Camada analítica consolidada, pronta para consumo por ferramentas de BI e análises.

Principais métricas:
- impressions
- clicks
- conversions
- cost

Dados agregados por data e campanha.

Tabela:
- mart_marketing_performance

---

## Segurança e Boas Práticas

- Nenhuma credencial sensível é versionada no repositório
- Valores sensíveis são injetados via variáveis de ambiente
- Serviços utilizam service accounts dedicadas
- Princípio do menor privilégio (least privilege)
- Serviços Cloud Run são idempotentes

---

## Diferenciais Técnicos

- Orquestração baseada em eventos
- Uso do Dataform como motor de transformação e versionamento SQL
- Arquitetura resiliente a reprocessamentos
- Código pronto para escalar horizontalmente

---

## 📬 Contato

Em caso de dúvidas ou sugestões, entre em contato com o mantenedor do projeto:

- [LinkedIn](https://www.linkedin.com/in/matheus-fuzati-de-carvalho-6a80a11a3/)
- [Email](mailto:fuzatimatheus@gmail.com)

---


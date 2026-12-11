# Azure architecture

![Regulatory Evidence Workbench Azure architecture](azure-architecture.svg)

This diagram shows the default `azd up` deployment defined in
[`deployments\main.bicep`](../../deployments/main.bicep). Infrastructure defaults
to North Europe; the Microsoft Foundry account defaults independently to Sweden
Central.

| Number | Component | Role |
| --- | --- | --- |
| 1 | Microsoft Entra ID | Single-tenant app registration for Container Apps built-in authentication (EasyAuth). Both apps admit only the approved user object ID. |
| 2 | Streamlit UI Container App | Browser interface on port 8501. Unauthenticated users are redirected to sign in. |
| 3 | FastAPI API Container App | API on port 8000. Unauthenticated requests receive `401`. Each app runs the shared Python services in process; the UI does not call the API. |
| 4 | Managed identities | `id-ui` and `id-api` access Container Registry, Blob Storage, AI Search and Foundry through scoped RBAC. |
| 5 | Blob private endpoint | Private endpoint in `snet-pe`; the linked `privatelink.blob` DNS zone resolves the normal Blob URL privately. |
| 6 | Blob Storage | `approved-documents`, `comparison-reports` and `poc-state` containers. Public network and shared-key access are disabled. |
| 7 | Azure AI Search | Basic service with `fidelity-sources` and `fidelity-reports` indexes, semantic ranking and 1,536-dimension vectors. |
| 8 | Foundry IQ knowledge bases | `fidelity-sources-kb` and `fidelity-reports-kb` provide extractive retrieval over the Search indexes. |
| 9 | Foundry Agent Service | Versioned prompt agents: `security-requirements-analysis` for saved comparisons and `fidelity-evidence-chat` for evidence chat. |
| 10 | Foundry Models | GPT-5.4 mini Global Standard deployment (250 capacity units) and `text-embedding-3-small`. Regulatory mapping and translation call the model directly. |
| 11 | Container Registry | Basic registry for azd remote image builds; apps pull images with `AcrPull`. |
| 12 | Log Analytics | Container Apps environment logs with 30-day retention. |
| 13 | Key Vault | Stores the 180-day Entra client secret referenced by the application deployment. Public network access is disabled. |

The Search vectorizer uses the Search service's managed identity to create query
embeddings. The azd postprovision hook creates the Search indexes, knowledge
sources, knowledge bases and prompt-agent versions. Optional no-auth demo mode
skips Entra setup and disables EasyAuth; it is not shown.

## Updating the diagram

Edit [`azure-architecture.drawio`](azure-architecture.drawio) in draw.io, then
export the SVG and PNG with the same names. The diagram uses the official
[Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/)
and [Microsoft Entra architecture icons](https://learn.microsoft.com/entra/architecture/architecture-icons)
under Microsoft's icon terms.

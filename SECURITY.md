# Security policy / Política de segurança

This early community edition is intended for local, single-user use. Do not expose it directly to the public internet or treat it as a multi-tenant service. Configure RADAR_API_TOKEN before using any remote network; use TLS and an authenticated reverse proxy if deploying remotely after review.

Use only trusted, explicitly allowlisted RSS hosts and URLs you are authorized to access. The current hostname allowlist is not a complete network egress sandbox. Restrict outbound connections in deployments. Feed URLs may contain private identifiers; never commit real URLs with personal query parameters, tokens, databases or logs.

Report suspected vulnerabilities privately to the maintainer through GitHub's private vulnerability reporting feature if enabled. Do not post credentials or exploitable details in public issues.

Antes de publicar uma versão, revise dependências, permissões, configurações, credenciais, dados e histórico de commits. Não há auditoria independente nem garantia de segurança nesta versão.

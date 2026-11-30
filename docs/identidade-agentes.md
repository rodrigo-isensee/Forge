# Identidade separada para os agentes

Para quem: o dono de um repositório que usa o time de agentes. Cartão: BP9-IDENTIDADE-AGENTES (origem `docs/propostas/boas-praticas-1911.md`, linha BP9; desenho em `docs/propostas/bp9-identidade-agentes.md`). Só texto: este guia não troca credencial nem altera regra de proteção. Quem executa cada passo é o dono (`R-CONFORMIDADE`). Custo: zero (`R-CUSTO`).

## Por que separar
Se os agentes usam a conta do dono, o GitHub não distingue o clique dele do de um agente: `gh auth status` mostra a mesma conta, e o evento não traz `performed_via_github_app`. Três danos:
- Auditoria: o histórico do PR e o `git log` não dizem quem fez o quê.
- Proteção: conta de administrador pode desfazer ruleset e check obrigatório; com ela nos agentes, a trava não vale contra eles.
- Alcance: um token da conta do dono alcança todos os repositórios dele; um vazamento (chat, log, commit) vale tudo isso.

## Escolha da identidade (gratuitas)
| Opção | Escopo | Validade do token | Quando serve |
|---|---|---|---|
| A. Conta de robô colaboradora, token classic `repo` | todo repositório a que o robô tem acesso | até 90 dias | repositório de conta pessoal, caminho mais simples |
| B. Conta de robô, token fine-grained | um repositório | até 1 ano | repositório de organização (ou da própria conta do robô) |
| C. GitHub App privado, instalado só no repositório | um repositório | 1 hora, renovado por quem gera | escopo mínimo e validade curta em conta pessoal; pede chave privada e gerador de token |

Regras comuns às três:
- Papel **Write** (A e B) ou só `Contents: write`, `Pull requests: write`, `Metadata: read` (C). Nunca administrador, `Administration`, `Secrets` nem `delete_repo`.
- **`workflow` só sob pedido** (abaixo): nenhum token de agente o recebe por padrão.
- Validade curta e lembrete 10 dias antes de vencer (A e B). Nunca "sem expiração".
- A chave ou o token mora fora do repositório e fora do alcance do agente (arquivo de ambiente do dono protegido contra edição; leitura negada a `~/.ssh`, `~/.config/gh` e similares). Nunca em conversa, commit ou log.

## Como o dono troca o token
Os passos de cada opção ficam na documentação do GitHub, que muda de tela com frequência; confira o texto contra a tela e, se divergir, pare e pergunte. O resumo:
1. Criar a identidade (conta de robô com e-mail próprio e verificação em duas etapas, ou o App privado instalado só neste repositório).
2. Dar o papel mínimo acima no repositório.
3. Gerar o token com o escopo da opção escolhida e copiá-lo direto para o gerenciador de senhas.
4. Em um terminal fora da conversa com o agente, trocar o valor do token no arquivo de ambiente do dono. **Antes**, guardar o valor antigo (caminho de volta). Fechar e reabrir a sessão.
5. Conferir numa sessão nova: `gh api user --jq .login` (o robô, não o dono) e `gh api repos/<dono>/<repo> --jq .permissions` com `admin: false`.
6. Revogar o token antigo da conta do dono quando a troca estiver confirmada.

Autor dos commits: com identidade própria, o agente commita com o nome e o e-mail dela (variáveis `GIT_AUTHOR_*` e `GIT_COMMITTER_*` no ambiente do projeto), e o dono segue com os dele. Assim o histórico separa os dois.

## O que muda nas regras de proteção
- A trava de checks passa a valer para os agentes, porque a identidade deles não é administradora e não está na lista de exceção. Confira em Settings > Rules > Rulesets que "Write" e "Maintain" não estão na Bypass list.
- O dono continua sendo quem aprova, rotula (`afrouxa-regra`) e mescla na `main`.
- Ruleset, check exigido, segredo e `environment` seguem do dono (`R-CONFORMIDADE`): o agente propõe, não altera.
- Repositório privado em plano gratuito não tem proteção de branch; subir de plano custa dinheiro e é decisão do dono (`R-CUSTO`).

## `workflow` só sob pedido
Arquivo em `.github/workflows/` exige o escopo `workflow`, que o token do agente não tem, de propósito. Caminho padrão: o `devops-engineer` prepara a mudança em branch local, com commit, e o `tech-lead` entrega o comando exato de envio; o dono o executa com a própria credencial. Um segundo App só com `Workflows: write` (token de 1 hora gerado pelo dono por pedido, sem chave guardada na estação) é possível, mas o ganho é pequeno e a chave extra é superfície nova; não é o padrão.

## Fora do escopo
Dar administração ao agente (nunca); mudar rulesets ou a lista de exceção (do dono); assinatura de commit pelo robô (depois do autor separado); automação do gerador de token do App (cartão próprio).

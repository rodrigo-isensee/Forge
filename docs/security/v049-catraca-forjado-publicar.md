---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-forjado-publicar
commit: 4877e92cd298454b301bfc506bffd8f3d94742a9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1199, PR 1365, PR-3 do desenho catraca-aprovado-forjado)

- ci: 4877e92cd298454b301bfc506bffd8f3d94742a9 verde

Diff lido: `a77c177d..4877e92c` (4 agentes, `skills/briefs-e-conferencia/envio-de-parecer.md`, fragmento). 0 linhas de código; o controle continua no `publicar` e nos hooks, que este PR não toca.

## Gatilhos
Gatilhos: controle do Forge (envio e publicação de parecer de portão, ADR 0019 CA3)

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. As duas perguntas do brief:

- **O texto novo não abre caminho para publicar parecer de outro papel nem de outro head.** O passo 2 só manda usar o comando, e quem decide é o código, que o PR não muda:
  - outro papel: `recusa_do_publicar` (`bin/forge-check:4670-4695`) exige o caminho `.forge/pareceres/<pedido>/<tipo>.md` com `pedido:` e `tipo:` iguais e o último registro de `autoria.jsonl` daquele caminho com o sha256 do texto e o papel de `PAPEL_DO_PARECER[tipo]` (M9.1);
  - outro head: `pr_aberto` (`bin/forge_pareceres.py:136-155`) recusa `commit:` diferente do `headRefOid`, PR de outro repositório ou mais de um PR aberto (M18.1);
  - outra conta: `publicar` (`bin/forge_pareceres.py:381-406`) recusa a sessão que não é a dona (M1.4);
  - código da branch: o texto pede o comando do plugin pelo nome, e o hook barra o `PATH` trocado e o módulo de uma cópia (`hooks/conformidade.py:3047-3077`, M10.1); status e comentário por `gh api` cru seguem barrados (M4.2).
  - `.forge/` é ignorada (`.gitignore:20`): o `git add` explícito do passo 3 não leva a cópia publicada para a branch.
- **Tirar `git pull --rebase` dos quatro agentes não enfraquece controle.** Era receita de recuperação, não guarda: ela segue no passo 4 da skill (`envio-de-parecer.md:14`), citada na mesma frase de cada agente, e no `- envio:` do brief. Não é invariante (`tests/config.json`, grep vazio) nem texto de `docs/regras/`. Os bloqueios de `--force`, merge e `pull` com rebase nas branches de integração são do hook (`hooks/conformidade.py:259`, `:314`, `:3468-3485`, R-VERIFY), não desse texto.

Nota para a correção do A1 do review (corrida de portões paralelos: `forge_pareceres.py:148`): se a saída for o `publicar` aceitar um `commit:` ancestral do head, a condição precisa ser que **todos** os commits entre os dois toquem só arquivos de parecer (`docs/reviews/`, `docs/qa/`, `docs/security/`, `docs/devops/`, fora `docs/security/aceites/`). Sem isso, um commit de código entra sob o aprovado publicado no head anterior. Isso fica para o desenho do item que fizer a correção, que vai precisar de parecer de segurança próprio.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff, do `publicar` e do hook no head; CI lido pelos check-runs do `commit:`. Não rodei o `publicar`: ele grava comentário e status no PR, o brief não pede isso, e o head já avançou para 9f64e344 (parecer do review), então ele recusaria.

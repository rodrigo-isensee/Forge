---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-obsoletas-parecer
commit: ef4a4e88cfb50e49de2981842ec1b8c27c504bb4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052 E900.17 (PR 1735)

- ci: ef4a4e88cfb50e49de2981842ec1b8c27c504bb4 verde

## Achados
- A1 (recomendado) agents/devops-engineer.md:17 · o texto manda gravar em `docs/devops/<pedido>.md`, mas a exceção só reconhece o nome do ramo; quem seguir o texto ao pé da letra ainda cancela a rodada. Alinhar o texto ao nome do ramo, já usado nas entregas recentes.
- A2 (recomendado) tests/test_ci_nao_cancela_parecer.py:83 · o nome do teste diz que o devops não conta como parecer; agora conta o do ramo. O caso segue certo (`a.md` no ramo `x`), só o nome envelheceu. Renomear no próximo toque.

## Parecer
Aprovado. O diff faz o que o cartão pede e nada além.

- **Alcance da exceção:** vale só para `docs/devops/<último segmento do ramo>.md`, por comparação literal do caminho inteiro (`.github/workflows/obsoletas.yml:42`). Outro documento da pasta, subpasta, outra extensão ou prefixo antes de `docs/` cancela, e um arquivo de código junto do parecer também. Os testes cobrem cada um desses casos.
- **Comentário do arquivo:** as linhas 3 a 7 dizem o que o código faz, inclusive que o nome vem do último segmento do ramo e que o resto de `docs/devops/` é documento. O comentário de `.github/workflows/ci.yml:36` ficou atrás; já é o A1 do parecer de devops.
- **Limite do nome:** um documento comum que tenha o mesmo nome do ramo passaria por parecer. O efeito é só uma rodada anterior terminar; o commit novo tem a própria rodada.
- **Testes:** rodam o script real do job com um `gh` falso. Os dois mutantes declarados cobrem os dois lados da guarda: tirar a exceção e alargá-la para a pasta toda.
- **Afrouxamento real: não.** Nenhum check, permissão ou exigência de merge muda; só deixa de ser interrompida uma rodada já em andamento.
- **Tamanho e histórico:** um commit, um comportamento, fragmento de changelog presente e critério de reversão no PR.

Provas: `tests.test_obsoletas_parecer` e `tests.test_ci_nao_cancela_parecer`, 11 testes, OK; suíte e mutação do diff verdes no CI do commit revisado. Não verificado: `actionlint` e `zizmor`, ausentes nesta estação (A2 do parecer de devops), e o cancelamento num envio real ao GitHub só com o parecer de devops enquanto a rodada anterior ainda corre.

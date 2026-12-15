---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-prazo
commit: e9b5a1ad156611a3652d46df813a518d06ee8757
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (PR 1498, prazo por spec no job `mutantes` do diário, E1.2254)

## Parecer
Aprovado. O diff de código é um passo só do job `mutantes` em `.github/workflows/diario.yml` (8 adições, 1 remoção; um comportamento, dentro do H1): `command -v timeout` ou sai 1, cada spec sob `timeout 900`, rc 124 nomeia a spec, marca `ruim=1` e o laço segue, outro rc diferente de 0 mantém a mensagem de sempre, e cada spec grava `spec <caminho> <n> s` no resumo antes da decisão (a spec que estourou também). Faz o que o cartão pede, sem mexer em matriz, fatia, `timeout-minutes` nem no job `cartao`.

Leitura (regras "leitura" do `praticas.md` que alcançam o diff):
- Correção do shell: sob o `bash -e` do passo, `|| rc=$?` captura a saída sem abortar; `${linha%% *}` tira o `--ids` do nome no resumo; o `bin/forge-mutante` não usa 124 como saída própria (busca no arquivo), então o 124 é só o do `timeout`. O `timeout` sem `--foreground` sinaliza o grupo de processos; o resto (filhos em sessão própria, `-k`) já está no parecer de devops e nas ideias.
- Testes: `tests/test_diario_mutantes_prazo.py` extrai o laço do yml e o executa com bash `-eo pipefail`, `PATH` próprio, ambiente limpo e um `forge-mutante` falso; cobre spec lenta, todas verdes, mutante vivo, `--ids` e nome hostil, `timeout` ausente e o resumo. Cada guarda mudada tem mutante declarado em `tests/mutantes/v049-diario-mutantes-prazo.json`, morto por teste de comportamento do ramo de falha; o do número do prazo (900 para 9000, linha 148) morre pela contagem do texto extraído, mas a linha já tem dois mutantes de comportamento.
- Regras com ID: fragmento em `changelog.d/`, sem custo novo de CI (`R-CUSTO`), nada específico de projeto (`R-NEUTRO`). Critério de reversão no PR.
- Commit: um só, Conventional Commits em português, mensagem clara.

Ferramenta (citada, sem refazer): segurança e devops aprovados no mesmo `commit:` (`docs/security/v049-diario-mutantes-prazo.md`, `docs/devops/v049-diario-mutantes-prazo.md`); a recomendação do devops sobre `-k` já está nas ideias e não se repete aqui. Rodados à mão só os afetados: `python3 -m unittest tests.test_diario_mutantes_prazo tests.test_diario_mutantes_matriz` com 11 testes OK, e `bin/forge-mutante tests/mutantes/v049-diario-mutantes-prazo.json --processos 1` com os 8 mutantes mortos (linhas 142, 148, 149, 150 e 151).

- ci: e9b5a1ad156611a3652d46df813a518d06ee8757 verde
Run CI 49431671694, Catraca 49431671693 e Obsoletas 49431671761 do `commit:`, todos `completed success`.

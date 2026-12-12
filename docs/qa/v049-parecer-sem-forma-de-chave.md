---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-sem-forma-de-chave
commit: 19748084ea3b12a808f5418b9fcbbe772713f8b3
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049-parecer-sem-forma-de-chave (PR 1420, E1.1649), revalidação

Revalidação do A1 do parecer reprovado em cbd57b87 (código 74c74e80). Delta de código lido com `forge-check parecer delta`: intervalo 74c74e80..19748084, no domínio só `tests/test_modelos_parecer_avisos_2.py` (7 linhas) e `tests/mutantes/v049-parecer-sem-forma-de-chave.json` (novo, M1 a M4). A receita e o script do passo Segredo não mudaram.

- ci: 19748084ea3b12a808f5418b9fcbbe772713f8b3 verde

`gh pr checks 1420` no head: suíte 1 a 10 de 10, bateria (passos), (pareceres), (python 3.14), (verificações longas), instalação, teto de pulados, catraca, catraca (conferência) e árvore já provada: pass. Só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Receita traz a frase do item 5 | test_receita_avisa_do_passo_segredo | frase removida | passou (inalterado) |
| Receita não traz forma que o passo reprova | test_receita_nao_traz_padrao_que_o_passo_reprova | cada um dos 7 padrões | passou (inalterado) |
| Padrões lidos pegam a forma de cada classe (AR-4) | test_padroes_lidos_pegam_a_forma_de_cada_classe | uma amostra por padrão (sk-, gh*_, github_pat_, AKIA, chave privada, senha, caminho pessoal); cada padrão precisa de ao menos uma amostra | passou; cai com cada um dos 4 mutantes (A1 resolvido) |
| Passo Segredo passa sobre a receita | `scripts/verificar-contribuicao.sh` | n/a | passou: "nenhum segredo nem caminho pessoal no diff contra origin/develop" |

## Cenários e resultado real
- `python3 -m unittest tests.test_modelos_parecer_avisos_2 tests.test_testes_tocados tests.neutralidade`: 227 testes, OK, 1 pulado (alheio ao diff). Com `-I` o módulo `tests` não importa (o `-I` tira o diretório atual do caminho); rodei sem `-I`. AR-5 vale para quem decide; este teste só lê arquivos do repositório.
- Mutantes: `bin/forge-mutante ... --base cbd57b87` recusou pela carga (`load1/nproc 1.00 no teto 0.75`, "Nada foi executado"; o semáforo da máquina também indisponível no sandbox). Rodei à mão, na cópia com o script restaurado depois (`git status` limpo), cada mutante da spec contra a classe `ReceitaDeEnvioSemFormaDeChave`:
  - M1 `sk-` vira `sk-X`: cai test_padroes_lidos_pegam_a_forma_de_cada_classe (morreu).
  - M2 `gh[pousr]_` vira `ghX[pousr]_`: morreu.
  - M3 `github_pat_` vira `github_patX_`: morreu.
  - M4 `AKIA[` vira `AKIAX[`: morreu.
  - Controle sem mutante: classe OK. Os 3 que sobreviviam em cbd57b87 (chave de serviço, de nuvem e token de forja) agora morrem.
- Vermelho antes do verde: não muda no delta; o do parecer anterior segue (1 teste cai na base, os outros dois são guardas provadas por mutação).

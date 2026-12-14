---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pq-variavel-toda-cerca
commit: a0df797bc7bd3ee9870398a14eebf474bfa275bf
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 pq-variavel-toda-cerca (E1.2027), PR 1462, volta 1

- ci: a0df797bc7bd3ee9870398a14eebf474bfa275bf verde

Contagem por severidade: 0 crítico, 0 alto, 0 médio, 0 baixo. Revalidação só do delta `bf6f2188..a0df797b` (`tests/test_pq_sem_variavel_skills.py`); o head do origin (`61686514`) só soma o parecer de review.

## Achados
- A5 (recomendado) tests/test_pq_sem_variavel_skills.py:51 · o fechamento de `_cercas` (mesmo caractere, tamanho igual ou maior, sem texto) não tem teste: os mutantes "fecha sem comparar tamanho", "fecha por qualquer marca" e "fecha com texto" sobrevivem. Falso negativo só com cerca aninhada (4 crases com ```bash dentro); a base não lia isso. Vira cartão.

## Achados da 1.ª rodada
- A1: resolvido. `_cercas` lê abertura com recuo, texto e 3 ou mais crases ou til; o teste e cobre texto, shell-session, recuo, 4 crases, til e duas cercas seguidas.
- A2: resolvido. `test_e` e `test_f` novos; vermelho abaixo.
- A3: resolvido. "``` bash", "```bash {attr}", zsh, Bash, sh e sem linguagem recuados e "~~~" lidos (`test_f`); limite declarado no docstring (`{.bash}`, citação `> `, recuo de 4 ou mais).
- A4: aceito. A spec do `forge-mutante` segue só no texto da skill; o parse foi provado por mutação manual (abaixo).

## Critério → teste → resultado
| Critério (E1.2021) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma linha de comando da skill é recusada pelo hook | `test_a_…` | mínimo de 6 linhas por `glob` | passou |
| Arquivo novo com `$TMPDIR` ao lado do envio reprova, e só ele | `test_b_…` | forma recusada no meio da frase | passou |
| A forma boa segue liberada | `test_c_…` | forma lida da SKILL.md | passou |
| Cerca sem linguagem, sh, shell, console lida; json não | `test_d_…` | marca vazia; json fora | passou |
| Bash depois de outra cerca não vira prosa (A1) | `test_e_…` | texto na abertura, recuo, 4 crases, til, cercas seguidas | passou |
| Formas de abertura extras lidas; text com texto não (A3) | `test_f_…` | espaço, atributo, caixa, zsh, recuo, til | passou |

## Execução
- Local no head: `python3 -m unittest tests.test_pq_sem_variavel_skills` → `Ran 6 tests ... OK`.
- Vermelho (manual, em cópia; o `forge-testes --vermelho` não prova este item, pois a guarda mora no arquivo de teste): troquei `_cercas` pela versão de `bf6f2188` e rodei o módulo: `FAILED (failures=11)`, em `test_e` (6 casos) e `test_f` (5 casos). Com o parse novo, OK.
- Mutação manual do parse (cópia, módulo inteiro): sem recuo → 2 falhas; só 3 crases exatas → 2; sem `lower()` → 1; sem zsh → 1; sem til → 2; todos mortos. Sobreviveram os 3 do fechamento (A5).
- Mutantes da spec: `bin/forge-mutante tests/mutantes/v049-pq-variavel-toda-cerca.json --base bf6f2188` recusado de novo pela carga (`load1/nproc 1.00 no teto 0.75 ou acima`, "Nada foi executado"; `base=bf6f21888e0c707794d96435da92103e2a77176c mb=bf6f2188… rev=61686514…`): sem veredito, não contornado. À mão no head, os 3 blocos (sem linguagem, sh, console) no `envio-longo.md`: os 3 deram `FAILED (failures=1)`, mortos.
- Cobertura de guarda: o delta é só código de teste; nenhuma condição de `bin/`, `hooks/` ou `.githooks/`.
- CI de `a0df797b` (check-runs): todos `success` (suíte 1 a 10/10, bateria pareceres, passos, python 3.14, verificações longas, instalação, catraca, catraca (conferência), teto de pulados); o resto `skipped`.
- Janela de carga: `cpu.pressure` inexistente no cgroup; `cpu.stat` lido (usage_usec 23196390466 ao fim); a máquina esteve no teto de carga na hora do `forge-mutante`.

## Parecer
Aprovado no head a0df797b: A1 a A3 resolvidos com teste que falha antes, A4 aceito, A5 recomendado vira cartão.

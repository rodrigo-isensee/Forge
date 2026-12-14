---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-sem-forma-de-chave
commit: 19748084ea3b12a808f5418b9fcbbe772713f8b3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1687, PR 1420, revalidação da volta 1 E1.1670)

- ci: 19748084ea3b12a808f5418b9fcbbe772713f8b3 verde

## Escopo lido
- Revalidação: `forge-check parecer delta` sobre o parecer anterior (`f9ad9606`, aprovado no `74c74e80`) deu no domínio só `tests/mutantes/v049-parecer-sem-forma-de-chave.json` (novo, M1 a M4) e `tests/test_modelos_parecer_avisos_2.py` (+6 -1); li só esse delta (`cbd57b87..19748084`, 2 arquivos, 52 linhas). Os commits `2edc20e7` e `cbd57b87` são pareceres.
- `forge-check classe --base origin/develop`: classe C (skill), portões review, qa e revisao-seguranca no mesmo head. Sem código de produção (R-REVIEW H1).

## Verificação
- CI do head (`gh pr checks 1420`): tudo verde fora `bateria (espera parecer)`, pendente à espera do parecer.
- Teste no head: `python3 -m unittest tests.test_modelos_parecer_avisos_2`, 5 testes, OK.
- A1 da rodada anterior fechou: as amostras agora cobrem os 4 padrões de prefixo de chave, montadas por concatenação, e o laço inverso exige que cada padrão lido do script pegue ao menos uma amostra (os 7 padrões têm amostra).
- Mutantes: `bin/forge-mutante tests/mutantes/v049-parecer-sem-forma-de-chave.json --processos 1`: M1 a M4 morreram (`scripts/verificar-contribuicao.sh:17` a `:20`); `--conferir --base c47babc8`: o trecho de cada spec está no lugar.
- R-NEUTRO: as amostras são sintéticas (repetição de uma letra) e o caminho pessoal usa nome genérico; nada de projeto.

## Parecer
Aprovado. O delta faz o que o A1 pedia, sem mudar a frase nem o resto da classe de teste, e a spec de mutante declara um mutante por padrão de prefixo, todos mortos.

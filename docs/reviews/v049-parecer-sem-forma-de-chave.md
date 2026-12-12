---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-sem-forma-de-chave
commit: 74c74e80a57c904d81255346df8498273c50deb5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1661, PR 1420, E1.1649)

- ci: 74c74e80a57c904d81255346df8498273c50deb5 verde

## Escopo lido
- Diff `c47babc8..74c74e80`: 3 arquivos, 35 linhas; 1 linha de skill (`skills/briefs-e-conferencia/envio-de-parecer.md`, item 5), a classe `ReceitaDeEnvioSemFormaDeChave` (3 testes) em `tests/test_modelos_parecer_avisos_2.py` e o fragmento `changelog.d/v049-parecer-sem-forma-de-chave.md`. Sem código de produção (R-REVIEW H1: dentro do teto).
- Primeira rodada: `forge-check parecer delta` não achou parecer anterior desta branch.
- `forge-check classe --base origin/develop`: classe C (skill), portões review, qa e revisao-seguranca no mesmo head.
- `docs/engineering/praticas.md` não tem regra "decidida por: leitura"; nada a ler por ela.

## Verificação
- CI do head (`gh pr checks 1420`): tudo verde fora `bateria (espera parecer)`, pendente à espera do parecer.
- Teste no head: `python3 -m unittest tests.test_modelos_parecer_avisos_2` com 5 testes, OK.
- Teste na base (árvore da `c47babc8` com o teste novo): falha `test_receita_avisa_do_passo_segredo` (a frase não existe), os outros passam. Vermelho na base, verde no head.
- Sonda do mínimo: removida uma linha do vetor `segredos=` do script numa cópia, `padroes_do_passo_segredo` falha com "6 not greater than or equal to 7"; o teste segura a perda de padrão.
- Sonda do padrão: acrescentada à receita, numa cópia, uma linha com o prefixo de chave de acesso de nuvem seguido de 16 maiúsculas; `test_receita_nao_traz_padrao_que_o_passo_reprova` falha nesse padrão. A tradução dos padrões POSIX para o `re` funciona.
- R-NEUTRO: a frase descreve a chave pela classe (token de forja, chave de acesso de nuvem, cabeçalho de chave privada), sem forma de chave nem nome de projeto.
- Mutante: o diff não tem guarda em código de controle (só asserção de teste e texto de skill); a falta de `tests/mutantes/v049-parecer-sem-forma-de-chave.json` não é falta.
- Entregar do brief 876 contra o commit `74c74e80`: frase, classe de teste e fragmento presentes; nada pendente.

## Achados
- A1 (recomendado) tests/test_modelos_parecer_avisos_2.py:53 · As amostras cobrem chave privada, senha e caminho pessoal; os 4 padrões de prefixo de chave (o foco do item) ficam sem amostra, e uma tradução que os quebre deixaria o teste de ausência verde à toa. Uma amostra montada por concatenação para cada um.

## Sondas

## Parecer
Aprovado. Muda o que o pedido pede (uma frase e o teste que a cobra), o teste é vermelho na base e verde no head, segura a perda de padrão do script (mínimo 7) e a frase passa no próprio passo Segredo. A1 é recomendação e vai às ideias depois do merge.

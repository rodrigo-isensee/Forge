---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-quedas-aceitas
commit: a86e4e2532583df627b941ca3a2d207b9dbbc8c5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2091, PR 1473, aviso do rascunho lista as quedas de contagem aceitas, head a86e4e25)

Gatilhos: controle do fluxo de PR (`bin/forge-abrir-pr`, caminho do rótulo do dono da catraca), sem regra de `docs/regras/`, workflow nem `tests/catraca.py` tocado.

## Resumo
1.ª rodada, intervalo `ae04ec12...a86e4e25` (1 commit de código, 4 arquivos: `bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, o JSON de mutantes da branch e o fragmento de changelog). Depois dele só entra o parecer de review (a4e58eaf); `git diff a86e4e25 a4e58eaf -- bin tests` vazio.

- ci: a86e4e2532583df627b941ca3a2d207b9dbbc8c5 verde

**Injeção de texto (`bin/forge-abrir-pr:99`, `:112-113`).** O aviso não repete a linha da catraca: remonta só os 3 grupos do `QUEDA` (`:58`), que casa por `fullmatch`. O grupo 1 é uma de 3 alternativas literais; os grupos 2 e 3 são só dígitos. A cauda `Por quê: .*` fica de fora. Nenhum caractere de controle, crase solta ou texto livre chega ao aviso, e a origem é a catraca local (`:276`, o `tests/catraca.py` do plugin, com mensagens montadas de contagens e textos fixos, `tests/catraca.py:560`, `:611`, `:1026`).

**Vazamento.** O aviso vai só ao stdout do terminal de quem abre o PR. Não entra no `--body-file` nem no título do `gh pr create` (`:286`); o corpo continua sendo o `corpo` dado. A saída nova não traz caminho, segredo nem dado do ambiente, só nomes de contagem e números que a catraca já imprime.

**O rótulo continua do dono.** `quedas_aceitas` só é lida dentro do ramo em que `so_falta_o_rotulo` (`:83-93`) já devolveu motivos. A decisão de abrir em rascunho e a regra de aceitar a queda só quando os testes apagados a explicam não mudaram. A função não aceita nada: ela só descreve. O `gh pr create` segue com `--draft` (`:286`), e a catraca do CI segue esperando o rótulo (`catraca` e `bateria (espera parecer)` no PR, com o rótulo ainda ausente). Toda linha `QUEDA` que chega ao aviso foi aceita pelo `so_falta_o_rotulo`: a queda que não é explicada vira motivo `None` e derruba o ramo inteiro (`:91-93`). Assim, o aviso não lista queda que o rótulo não cubra.

**Teste e mutantes.** `TesteApagadoDepoisDoPr` (7 testes) OK aqui. Os 2 mutantes de `tests/mutantes/v049-abrir-pr-quedas-aceitas.json`, aplicados à mão com restauração por Python, foram mortos: o que desliga a lista de quedas (`:112`) derruba o teste `a2` e o que deixa entrar linha fora do `QUEDA` (`:99`) derruba o `a1`. Mutante extra meu, que ecoa a linha crua da catraca (`return [x for x in linhas ...]`), sobrevive: ver A1. Árvore restaurada e limpa.

## Achados
- A1 (recomendado) tests/test_forge_abrir_pr.py:773 · não explorável: a cauda vem de texto fixo da catraca e vai só ao stdout local. O teste a2 só confere "caíram de"; o mutante que ecoa a linha crua da catraca (com "Por quê:") sobrevive. Afirmar o aviso exato fixa que só os 3 grupos do QUEDA saem.

## Detalhe dos achados
**A1.** Evidência: `tests/test_forge_abrir_pr.py:773` (`assertIn("caíram de", ...)`). Com `bin/forge-abrir-pr:99` trocado para devolver a linha inteira, a classe `TesteApagadoDepoisDoPr` passa (OK). Caminho de ataque: nenhum hoje. Quem escreve a linha é a catraca do próprio plugin, com textos fixos, e o destino é o terminal do autor. Severidade informativa. Correção mínima: no `a2`, afirmar o trecho exato `o rótulo cobre também as quedas de contagem: <contagem> caíram de N para M` e um `assertNotIn("Por quê", ...)` na linha do aviso. Esforço P. Dono: o autor da E1.2083, como cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

Ferramentas: leitura estática do diff e do entorno de `bin/forge-abrir-pr` e da origem das mensagens em `tests/catraca.py`; `TesteApagadoDepoisDoPr` e os mutantes à mão rodados aqui; CI pelos checks do PR 1473 (suíte 1 a 10/10, baterias, instalação, catraca e teto de pulados em `pass`; pendente só `bateria (espera parecer)`).

Lacuna: gitleaks fora do PATH, não instalado (R-CUSTO). O diff é código de mensagem, teste, JSON de mutantes e fragmento de changelog, sem forma de segredo.

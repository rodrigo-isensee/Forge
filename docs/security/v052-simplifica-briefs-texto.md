---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-briefs-texto
commit: 4a8a0049e012e5507648c67e7c414b5333beae0d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v052-simplifica-briefs-texto (PR 1927, E900.602)

Parecer sobre o PR inteiro, da base `e1f7809d` ao head `4a8a0049`: sete textos e o fragmento do changelog. Nenhum código, hook, regra, workflow nem `tests/config.json` no diff. Aprovado, sem achado.

afrouxamento real: não. Nenhum arquivo de `PROTEGIDOS` (`tests/catraca.py:48`) muda, e nenhum controle perde exigência.

- ci: 4a8a0049e012e5507648c67e7c414b5333beae0d verde

## Gatilhos
Gatilhos: nenhum

O review foi pedido pelo brief, por tocar texto que orienta os papéis e a skill `cyber-security`.

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Frases encurtadas:** em `agents/software-architect.md` e `agents/ux-designer.md` só muda a redação. Seguem o `R-DISCOVERY`, a validação só pela frase literal do usuário e o acionamento do `security-engineer`. Nenhum papel ganha ferramenta, escrita ou decisão.
- **Prova sem equivalente em leitura:** passa a ser `não cumprido` nos dois papéis sem Bash. Aperta: antes o texto não dizia o que fazer.
- **Correção de analisador (`skills/cyber-security/SKILL.md:17`):** falha fechado e vem conferida contra o leitor de referência. A exigência de reproduzir a lista inteira fica; saiu só a explicação dela.
- **Volta de achado de dimensão (`skills/checagem-do-brief/por-tema.md`):** o autor aplica a correção mínima já conferida ou prova que a dele cobre todas as formas listadas no achado; nenhuma das duas dispensa a revalidação.
- **Envio de parecer (`skills/briefs-e-conferencia/envio-de-parecer.md`):** o `<pedido>` do caminho é o que `bin/forge-check:5229` já cobra, e a recusa de caractere de controle no bloco de achados já existe (`bin/forge-check:5654`).
- **Leitura do log do CI (`docs/fechamento-integrador.md:47`, `docs/engineering/brief-checklist.md:15`):** o caminho literal do scratchpad da sessão troca a variável. Está na forma que `hooks/conformidade.py:1214` já aceita, e a recusa ao papel só de leitura segue igual (`hooks/conformidade.py:3447`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código citado. `tests/test_forge.py` foi rodado no head por outra instância deste papel, sem repetição aqui; suíte e mutação são as do CI. Nenhuma varredura de segredos foi rodada à mão; na leitura do diff inteiro não apareceu segredo.

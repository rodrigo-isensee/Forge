---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-decisao-pelo-bash
commit: ea94383a9ba3fb3a6348557c1b411168029fc21b
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052 E900.1442 (PR 2044, frase da decisão do dono escrita num pedido pelo Bash)

Gatilhos: controle do Forge (`hooks/conformidade.py`).

afrouxamento real: não. O diff só acrescenta uma recusa. O parâmetro `pela_ferramenta` dispensa apenas a conferência nova (`hooks/conformidade.py:2940`); a da linha protegida vem antes dela e segue valendo para todos (`:2937`).

## Respostas
Comparei a base (`ae85059e5d84c669901dd5d1289de9eda6cbe410`) com o head, entregando 48 comandos ao hook em pastas descartáveis, sem executar nenhum.

1. **A forja direta fecha?** Sim. A base aceitava e o head recusa: redireção, frase partida por aspas ou continuação de linha, caminho com `..` ou partido por aspas, link simbólico que já existe (arquivo e pasta), parte arquivada nova, e cópia ou troca de nome com a frase na mesma linha.
2. **O que era recusado passou a ser aceito?** Não, em nenhum dos comandos comparados. A escrita num pedido com linha protegida segue recusada, também depois de uma chamada da ferramenta na mesma linha.
3. **O uso legítimo segue livre?** Sim: ler, comparar, copiar para fora, anotar e arquivar pela ferramenta, `git add` e `git commit` do pedido com a frase na mensagem.
4. **Texto longo estoura o prazo?** Não. Com cerca de 140 mil caracteres, a chamada levou perto de 0,7 s, igual ou abaixo da base. Acima do teto do hook, a linha é recusada, como antes. As duas trocas de texto da conferência nova são lineares, e o prazo vencido recusa.

## Limites conhecidos
A conferência lê o texto da linha de comando; o que só se forma na execução fica fora do alcance dela, como `docs/hooks.md` já diz. Esses casos já passavam na base, exigem intenção de contornar e não pioram com este PR. Não bloqueiam: fechar uma grafia por vez não fecha a família, que pede corte próprio, com matriz.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: os 3 testes de `tests/test_decisao_pelo_bash.py`, OK, e a comparação acima. Suíte e mutação da spec do diff: só no CI, verdes. Varredura de segredo e de dependência à parte: não se aplica, o diff não toca nenhuma das duas.

- ci: ea94383a9ba3fb3a6348557c1b411168029fc21b verde

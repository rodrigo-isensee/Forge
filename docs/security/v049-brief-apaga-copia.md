---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-apaga-copia
commit: 3ea019f0487838b565341b90bcb4f0b4a1927e2f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, o brief diz que a cópia sai só pelo `forge-copia limpar` (PR 1892, E1.4205)

**Aprovado, sem achados.** O diff acrescenta uma frase fixa à linha da cópia. Nenhuma conferência do selo afrouxa, a frase aponta para a ferramenta que tem as travas, e nenhum nome entra nela.

- ci: 3ea019f0487838b565341b90bcb4f0b4a1927e2f verde

afrouxamento real: não. Nenhuma recusa, teto, expressão ou regra muda no código. A única conferência que depende do texto (`molde_da_copia_do_parecer`, `bin/forge-check:13045`) compara a linha inteira e passa a exigir também a frase nova.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, porque `bin/forge-check` é arquivo protegido e a frase trata de apagar cópias.

## O que foi conferido
- **Selo.** O molde nasce da mesma função que gera a linha (`bin/forge-check:12496`), então os dois mudam juntos. Na sonda local, a linha canônica casa e nove variações são recusadas: sem a frase, com a proibição trocada por permissão, com a frase repetida, com texto a mais no fim, com outra cópia, com sha velho, com metacaractere, com `..` no caminho e com outro repositório. O brief de parecer com repositório de código à parte, gerado antes e selado depois, falha fechado, como o PR declara.
- **Outros leitores da linha.** As duas expressões de `hooks/agentes.py:971` e `:972` seguem extraindo o caminho certo nas formas "(novo)" e "(já criada)": o trecho novo entre crases não começa por `/`.
- **Orientação de apagar.** A frase diz por onde a cópia sai, não manda apagar. O `limpar` (`bin/forge-copia:1562`) recusa destino fora da pasta das cópias, mudança local, trabalho fora da origem e item não acabado, e confere a sujeira de novo logo antes de apagar (`bin/forge-copia:1499`). A frase fala da "sua cópia" e a proibição de tocar a de outro agente continua nas quatro formas.
- **Injeção pelo nome.** `SAIDA_DA_COPIA` (`bin/forge-check:12493`) é constante, sem nome de cópia nem de branch. Os nomes que já estavam na linha continuam atrás da forma fechada (`valor_de_shell_seguro` e `copia_sugerida`). Na sonda, branch com crase, espaço, quebra de linha, `$(...)`, chaves ou `-` no início não gera cópia, e caminho com crase, espaço, `;`, quebra de linha ou `..` é recusado.
- **Testes.** A classe nova `BriefDizComoACopiaSai` passou aqui (4 testes). Suíte e mutação: só as do CI, verdes no head revisado.

## Limites
- A frase orienta, não impede: quem usar `rm` continua podendo. O PR declara isso, e não há controle que dependa dela.
- Não medi o efeito no disco nem rodei o `limpar`; as travas dele foram lidas no código, que este PR não toca.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Ferramentas:** leitura do diff, a classe nova de testes e sondas locais que só leem. O `gitleaks` não está no PATH: não houve varredura de segredo à parte; na leitura do diff não vi segredo nem dependência nova.

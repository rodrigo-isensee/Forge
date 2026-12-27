---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-previo-lento
commit: cbe095f559d1b38aff8311ae8bb24ae4a0308c0f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049 (PR 1841, conferência do head sem comparar as conferidas da base, E1.4133)

- ci: cbe095f559d1b38aff8311ae8bb24ae4a0308c0f verde

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, conferência de entrega do `forge-check pr` e classificação usada na validade dos pareceres).

## Conclusão
Aprovado, sem achado.

afrouxamento real: não. O filtro só tira candidatas da comparação, e a conferência só passa quando uma candidata que sobrou é aceita pelas mesmas checagens de antes. Tirar candidata pode, no máximo, recusar a mais.

**Uma entrega sem conferência passa a contar como conferida?** Não.
- `conferidas_a_comparar` (`bin/forge-check:2146`) devolve a própria lista recebida ou um subconjunto dela; não cria nem altera sha.
- O laço de `linhas_da_conferencia` (`bin/forge-check:2181`) mantém as quatro condições: head lido, commit existente com o sha exato, ancestral do head e `commit_vale` sem motivo. Lista vazia cai na recusa.
- **Histórico forjado:** a linha forjada passa pelas mesmas condições. O filtro não lhe dá poder novo.
- **Base trocada:** outra base muda quais candidatas saem, nunca acrescenta uma. O `commit_vale` recebe a mesma base de antes.
- **Git que falha:** falha em `merge-base`, `diff` ou `rev-list` devolve a lista inteira, o caminho de antes. O tempo esgotado sobe como exceção, também como antes.

**A recusa a mais acontece?** Não achei caso. Para a conferida ancestral da base e do head, o merge simulado dá a árvore do merge-base, e o arquivo de código que a branch muda diverge dela. O atalho do `commit_vale` sem divergência direta não a aceita, porque `trouxe_a_base` (`bin/forge-check:1034`) manda ao merge simulado.

**A classificação dos pareceres mudou?** Não. `codigo_pelo_nome` (`bin/forge-check:820`) entra no `classes_do_intervalo`. A diferença no termo `leve` só alcança nomes de `SEM_FORMA` fora de `TEXTO`, que já terminavam em `codigo`.

## Provas executadas
- Comparação do filtro com o caminho inteiro em 52 repositórios descartáveis com histórico sorteado (merge da base, merge que descarta a base, merge cruzado, código desfeito): 415 vereditos, todos iguais, 201 deles aceites. Na rodada em que contei (40 repositórios), o filtro tirou 34 candidatas.
- 685 nomes combinando as pastas das listas, prefixo `_` e extensões: nenhuma classe final diferente entre a condição antiga e a nova.
- `tests/test_previo_lento.py`: 5 testes verdes na minha cópia, com a falha de cada comando do git. `tests/test_pre_envio_brief.py`: 40 verdes.
- No CI deste commit, as 10 partes da suíte, a instalação e a mutação da spec do item estão verdes.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. Não rodei varredura de segredo; li o diff e não vi segredo. Não repeti a medida de tempo do corpo do PR.

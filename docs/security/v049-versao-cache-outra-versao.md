---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-cache-outra-versao
commit: f692b0a9dc30b74983b53452b9ecce303dc65884
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1659, cache de versão gravado por outra versão)

Escopo: `ler_o_cache` em `bin/forge-check`, os testes, a spec de mutantes e o fragmento, de `5a6daa60` a `f692b0a9`. Ameaça: V1.5 de `staging/seg-versao-nao-trava/ataques.md`, no quadro.

## Gatilhos
Gatilhos: guarda de versão VD-3 (arquivo de controle `bin/forge-check`).

## Achados

## Sondas

## Detalhe dos achados
Nenhum achado no que o PR muda. V1.5 está mitigada: o cache com `defasado` verdadeiro e `atual` diferente da versão da cópia sai como `erro` (`bin/forge-check:13644-13646`), que `avaliar_versao` transforma no aviso (`bin/forge-check:13673-13674`).

**Nenhum bloqueio passou a aviso.** O ramo mudado nunca devolveu `atrasada`: antes dava `ok` ou `erro`, agora dá só `erro`. Na escolha do mais grave (`GRAVIDADE_DO_CACHE`), `erro` fica abaixo de `correcao` e `atrasada`, então não encobre a prova de outra cópia. Sonda diferencial, `avaliar_versao` da base contra a do head, com a versão da cópia fixada em 1.0.0. Combinou `defasado`, `atual`, `ultima`, consulta desligada, projeto e clone da área com dois caches, a variável que desliga a verificação, e `pr`, `entrega`, `brief selar` e `docs`. Em 14720 avaliações:
- bloqueio na base e no head, texto igual: 1476; bloqueio que virou outra coisa: 0; bloqueio novo: 0;
- silêncio que virou aviso: 1040; aviso que só mudou de texto: 576;
- iguais nos dois: 10444 avisos e 1184 silêncios.

**Casos do brief de código:**
- (a) aviso, com rc e stdout iguais aos do cache em dia e sem a frase de bloqueio: `test_cache_de_outra_versao_avisa_e_nao_bloqueia` (`tests/test_forge.py`), em `pr`, `brief gerar`, `docs` e `entrega`;
- (b) cache da mesma versão e em dia, silêncio: o mesmo teste;
- (c) atraso provado na outra cópia, bloqueio nas duas ordens: `test_atraso_provado_na_outra_copia_bloqueia` (`tests/test_vd3_sem_marca.py`);
- (d) no Forge o cache não é lido: `test_no_forge_o_cache_nao_e_lido`, no mesmo arquivo.

**Texto do aviso.** O `atual` impresso é refeito a partir de números inteiros, então o conteúdo do cache não injeta texto nem caractere de controle na saída. A outra versão impressa vem do manifesto do próprio plugin.

**Ruído declarado: aceitável.** O aviso sai só no stderr, não muda rc nem stdout, e o hook `parecer` só age no bloqueio (`hooks/parecer.py:887-893`). Um reparo ao texto do PR: "até o dia seguinte" vale com rede. A consulta que falha regrava o registro antigo sem marcar o dia (`hooks/doutor.py:120-123`), e o aviso continua até uma consulta dar certo. Com escopos em versões diferentes ele também persiste, e esse é o efeito pedido por V1.5. O critério de reversão do PR deve contar com esses dois casos.

## Plano em cartões
Os dois itens são anteriores ao PR (mesmo resultado na base) e ficam fora do que ele muda.
- **Número gigante no cache do clone derruba a prova do projeto** (média, dono `forge:tech-lead`, esforço P). `versao_em_tupla` roda fora do `try` de `ler_o_cache` (`bin/forge-check:13641`). Com um `atual` de 5000 dígitos no cache do clone da área, a conversão falha e a exceção derruba a comparação inteira, inclusive a prova de atraso do projeto. Sonda: prova no projeto e esse cache no clone dão aviso, na base e no head; sem ele, bloqueio. Caminho: o agente que consiga gravar o `.forge/run` do próprio clone (o hook `conformidade` barra a escrita direta) roda o `pr` com a ferramenta atrasada. Correção mínima: a falha de conversão vira `erro` só daquele cache, dentro de `ler_o_cache`. Teste: os dois caches, nas duas ordens, bloqueiam.
- **`defasado` falso de outra versão segue calado** (baixa, dono `forge:tech-lead`, esforço P). Cache `defasado` falso com `atual` e `ultima` 8.0.0 e cópia em 1.0.0: silêncio na base e no head. É o escopo já atualizado que grava por último. O brief de código deixou este ramo fora de propósito, e há teste que o fixa (`test_nao_defasado_de_outra_versao_segue_calado`). Correção mínima: aviso quando a cópia é menor que `ultima`, também com `defasado` falso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do PR 1659 verde no head revisado, inclusive a suíte, a instalação e a mutação da spec do diff; pendentes só os checks que esperam o parecer e o rótulo do dono. Rodados aqui: `tests.test_vd3_sem_marca` (41, OK) e `tests.test_forge -k cache` (9, OK). A mutação local não rodou (máquina acima do teto de carga); vale a do CI. Varredura de segredo não foi rodada: o diff não toca segredo nem configuração.

---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-caminho-real
commit: 101f5f700028c8477426fc603b619ac599f29468
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (PR 1168, FORGE-COPIA-CAMINHO-REAL, entrega E1.98)

1.ª rodada no head 101f5f70 (E1.110), instância diferente do autor. Diff lido: `37d3e976...101f5f70` (bin/forge-copia, tests/test_forge_copia.py, as specs `v049-copia-caminho-real.json` e `-2.json`, o M7 da v0479-limpeza-fim-item e o fragmento changelog.d). O A1 da segurança (reflog, commit c67a7066) não é repetido aqui.

- ci: 101f5f700028c8477426fc603b619ac599f29468 verde

## O que conferi
- CI do head 101f5f70 (run 47261742503): todos os jobs concluídos e verdes, suíte 1 a 10, instalação, bateria (python 3.14, passos, verificações longas). Não rerrodei a suíte.
- Testes afetados, à mão no 101f5f70: `python3 -m unittest tests.test_forge_copia.Limpar`, 34 testes, OK.
- Mutantes das duas specs do item (`bin/forge-mutante --processos 1`, carga abaixo de 8): M1 a M9 mortos.
- Troca do valor esperado em `Limpar.test_head_solto_fica`: o caso novo (clone `--d2` em --detach num commit que só a `origin/melhoria/y` tem) recusa com "não está em origin/develop", e o caso antigo (HEAD solto na base, limpo) passa a ser apagado de propósito (`test_clone_em_detach_do_fechamento_e_apagado_sem_ler_o_gh`). Para o clone do fechamento, a troca é o que o cartão pede. Mas o teste antigo partia de um clone de item (`--branch melhoria/x`) e travava também esse caso, que nenhum teste trava agora: é o A1 abaixo. O M7 da v0479 realinhado mata com o mesmo teste.
- Caminho pedido: `destino_dentro` confere o caminho real antes, e o clone grava no caminho pedido (bin/forge-copia:418). O limpar resolve o caminho e acha o clone pelos dois (subtestes do `test_clone_pelo_link_...`, M7).
- Tamanho (H1): 35 linhas no bin, um comportamento.
- Regras de leitura do `praticas.md` (nomes, funções, duplicação, regras com ID): `fora_do_fechamento` é curta e tem nome claro. A comparação de origin repete a do forge-fechar, mas sem a normalização (A2).

## Achados
- A1 (bloqueante) bin/forge-copia:339 · clone de item (`--branch`) com PR aberto, posto em --detach na base, é apagado sem fim_do_item e com a mensagem "clone do fechamento". Antes ficava (LIMPEZA-AO-FIM-DO-ITEM). Reconheça o clone do fechamento: sem branch local além da padrão do clone, senão vale o fim_do_item (S1)
- A2 (recomendado) bin/forge-copia:322 · o origin é comparado cru, e o forge-fechar compara sem a barra e o `.git` finais (url_normal, #851). Um clone do mesmo repositório com a URL escrita de outro jeito fica sem motivo (sonda: barra final, rc=2 "clone de outro repositório fica"). Use a mesma normalização

## Sondas
- S1 · clone `--branch melhoria/x`, push da branch, gh com `OPEN false`, `git switch --detach origin/develop`, `forge-copia limpar <clone>` · espera: rc=2, o clone fica (o item não acabou) · obtido: rc=0, "apaguei a cópia ... em --detach (clone do fechamento; ...)", a pasta some

## Parecer
Reprovado por A1. A troca do valor esperado do `test_head_solto_fica` está certa para o clone `--d2`. Só que ela tirou a única trava do clone de item em --detach: quem sai da branch por um momento (`switch --detach origin/develop`) perde a cópia de um item com PR aberto. O git não perde nada (a branch está no origin), mas somem os arquivos ignorados, a instalação e o estado da cópia, e a mensagem diz que era o clone do fechamento. Sugestão: em `fora_do_fechamento`, recusar o clone que tem branch local fora da que o `git clone` cria (a padrão do origin), ou rodar o `fim_do_item` de cada uma dessas branches. Trave isso com um teste do ramo de falha (o S1) e um mutante na guarda nova. O A2 vira cartão depois do merge.

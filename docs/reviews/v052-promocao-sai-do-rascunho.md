---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: 2fef098e3914c450b7108fc9bd8d557000b301a7
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, E900.424 (PR 1807)

Reprovado por dois bloqueantes de correção pequena. O desenho serve: forma exata do comando, commit lido do remoto, recusa em toda leitura que falha e prazo próprio.

- ci: 2fef098e3914c450b7108fc9bd8d557000b301a7 verde

## Achados
- A1 (bloqueante) hooks/parecer.py:1034 · a conferência recebe só o sha da marca e relê a homolog pela referência local (scripts/promover-homolog.py:235), não pelo sha que o hook leu do remoto. Correção: passar também o sha da homolog, com teste. É o mesmo ponto do A1 da segurança.
- A2 (bloqueante) hooks/_comum.py:3073 · com carga de 2,5 por núcleo ou mais, a promoção fica com 7,5 s, não 40 s, e a marca aprovada é recusada: a métrica do item não se cumpre. critério mudou: é requisito do item, não só segurança. Correção: tratar PROMOCAO antes desta saída.
- A3 (recomendado) tests/test_hook_promocao_sai_do_rascunho.py:241 · os testes de prazo fixam a carga em 0.0 e por isso não viram o A2. Correção: repetir o caso dos 40 s com carga de 2,5 e de 4,0 por núcleo.
- A4 (recomendado) hooks/parecer.py:1038 · `checks_verdes` é a terceira leitura de CHECKS_EXIGIDOS e não olha os checks a mais que o destino exige, como o `forge-fechar --promover` faz. Correção: tirar a junção deste PR ou usar uma fonte só.
- A5 (recomendado) hooks/parecer.py:60 · se a junção ficar, exigir `--match-head-commit` igual ao sha conferido; a mensagem de uso do hook também o omite.
- A6 (recomendado) docs/hooks.md:25 · a página ainda diz que todo `gh pr ready` exige o parecer e que o `timeout` dos hooks é de 10 s (linha 173). Correção: descrever a promoção e o prazo de 45 s do `parecer`.

## Sondas
- S1 · gh pr ready promocao/0.2.0 (brinquedo, marca com parecer reprovado, referência local alterada) · espera: rc=2 · obtido: rc=0
- S2 · gh pr merge promocao/0.2.0 --merge (brinquedo, a mesma marca e o mesmo estado de S1) · espera: rc=2 · obtido: rc=0
- S3 · gh pr ready promocao/0.2.0 (relógio falso, decisão de 15 s, carga 2,5 por núcleo) · espera: rc=0 · obtido: rc=2

## Respostas às perguntas
1. **O caminho novo é o menor que atende à ordem?** Para o rascunho, sim, com os dois consertos. A junção não é necessária para isso: o `forge-fechar --promover` já retoma o PR aberto e o junta, preso ao commit da marca.
2. **A junção sai num corte à parte sem quebrar o resto?** Sim. Testei o corte numa cópia de rascunho: saem 22 linhas de `hooks/parecer.py` e 3 mudam. Todo caso de `ready` que rodou seguiu verde; só falharam os casos de `gh pr merge` e o teste da função retirada. O merge volta ao comportamento da develop. Nas specs, 10 dos 39 mutantes saem e 2 só mudam o texto procurado.
3. **O prazo maior alcança só essa linha?** Sim. Só `gh pr ready` e `gh pr merge` de `promocao/<versão>`, na forma exata, recebem 40 s. Os outros comandos seguem com 3 a 7,5 s. O defeito é o contrário: sob carga, nem essa linha recebe os 40 s (A2).

## Há afrouxamento real?
**afrouxamento real: sim.** Na develop, o hook recusa ao agente os dois comandos para `promocao/<versão>`; aqui, ele os aceita quando a conferência aprova. O PR declara isso. Tirar do rascunho está nas palavras da ordem do dono de 25/12, 22:14; a junção na homolog não está, e a decisão é dele. O A1 aceita além do declarado.

## Provas
- `tests.test_hook_promocao_sai_do_rascunho`: 22 testes, `OK`, na cópia de revisão.
- Controles das sondas: sem a referência alterada, a marca reprovada recusou com `rc=2`; com carga 0, 2,0 e 2,4 por núcleo, a decisão de 15 s passou.
- No corte de rascunho, 14 testes de `tests.test_hooks` escolhidos por nome (parecer, merge, timeout): `OK`. A suíte inteira não rodou no corte.
- Suíte e mutação das três specs: verdes no CI do commit revisado. O `gh` real não foi exercitado nesses comandos.

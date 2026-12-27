---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-parecer
commit: 5ca0eb4afe7f95423455db76c2725984c5c63835
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, o parecer já enviado não segura a cópia terminada (PR 1832, E1.4092)

## Achados
- A1 (recomendado) bin/forge-copia:167 · a opção nova solta também um caso raro sem relação com parecer, que a base segurava (reproduzido): objeto só local de um `git replace`. Segurar a cópia que tenha refs/replace, com teste, e corrigir no corpo do PR a frase de que a opção só aperta

## Parecer
Aprovado, com um achado recomendado. Li o diff inteiro contra a develop, com o desenho do corte 2 ao lado. Quem revisou não escreveu o código.

- ci: 5ca0eb4afe7f95423455db76c2725984c5c63835 verde

**Um comportamento e tamanho.** 28 linhas novas em `bin/forge-copia`, o único arquivo de código, dentro do limite de 150. O comportamento é um só: o rascunho igual ao enviado sai da conta. A opção nova do git serve a essa prova.

**Erro de leitura.** Todo erro segura a cópia: pasta ou arquivo que não abre, link em qualquer nível, arquivo que não é comum, tamanho acima do teto e `ls-tree` que falha. O aviso do `git status` é tratado antes e também segura.

**O código solta algo além do parecer idêntico ao enviado? Sim, num caso raro, o do A1.** Pela função nova, não: só sai da conta o rascunho com os mesmos bytes de um arquivo da árvore do HEAD, e a conferência que exige o HEAD na origem não mudou. A comparação aceita qualquer arquivo comum da árvore, não só os das pastas de parecer, como o desenho pede; nenhum byte não enviado se perde por isso.

**Por que o A1 não bloqueia.** Os arquivos da cópia são iguais aos do commit enviado. O que se perde é um objeto que só existe no git local, depois de um comando manual, e a base já soltava outros objetos desse tipo. Nenhuma cópia real tem `refs/replace` hoje.

**A opção nova no `BLINDADO` muda outro comando?** Só na cópia com `git replace`, e só nos comandos que leem commit ou árvore: a conferência de limpeza do `limpar` e do `varrer`. Neles o efeito vai nos dois sentidos: segura um caso que a base soltava no `limpar` e solta o do A1. A leitura de config, de branch e de refs remotas não depende disso, e o git da sombra e o da base de objetos já rodavam assim, pelo ambiente.

**Sondas em pasta descartável.** Seis situações, no `limpar` e no `varrer --apagar`, com o programa da base e o do head: cópia limpa, quatro formas de `git replace` e uma ref para objeto solto. O resultado final só muda nas duas formas que trocam a árvore.

**Cópias reais, só com `--seco`.** Às 02:10 de 27/12, sobre 105 entradas: 3 sairiam com o programa da base e 30 com o do head. Conferi à parte os 27 pareceres dessas 30 cópias: todos estão, byte a byte, na árvore do HEAD, em pasta de parecer, e nenhuma tem outra entrada além dos registros do Forge e do bytecode.

**Testes.** Os 14 de `ParecerPublicado` passaram na minha cópia. No CI deste commit passaram a suíte e a mutação das duas specs, com 16 mutantes.

**Afrouxamento.** O rótulo `afrouxa-regra` espera as três revisões. Guardar e conferir a saída do `varrer --seco` novo segue como condição da instalação, não deste merge.

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-parecer-de-volta
commit: d9b21280a0564bc37d4245949086ee79a3776a32
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052-entrega-parecer-de-volta (PR 2069, E900.1586)

O selo do brief ganha uma recusa: o brief de portão que manda tocar o parecer de outra branch. A conferência da entrega não muda e segue sendo a barreira.

- ci: d9b21280a0564bc37d4245949086ee79a3776a32 verde
- afrouxamento real: não. A mudança só acrescenta linhas de recusa ao selo; nenhum parecer passa a contar. O rótulo é pedido só porque o PR toca `bin/forge-check`, arquivo de controle.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`)

## Achados
- A1 (recomendado) bin/forge_parecer_de_volta.py:58 · não explorável: caractere nulo num caminho do `arquivos:` derruba o `forge-check brief` com erro cru (rc 1), e as outras recusas não são impressas; na base saía o `reprovado`. O selo recusa o caractere antes. Correção: pular ou recusar o nome com controle.

## Sondas

## Detalhe dos achados
A1: severidade informativa, esforço P, dono `software-architect` ou quem mantém o `bin/`. O veredito continua fechado; perde-se só o texto das recusas, e só na conferência avulsa (`bin/forge-check:13266` barra o caractere no selo).

O que foi conferido, com sondas em repositório descartável:
- **Nenhuma recusa antiga se perde:** a chamada só soma linhas (`bin/forge-check:11567`). Em seis briefs comparados entre a base e o head, toda linha de recusa da base saiu igual no head; a única diferença de veredito foi a recusa nova.
- **Módulo que falta ou falha:** ausente, o comando sai com rc 2 (`bin/forge-check:14239`); com erro de sintaxe, exceção ou função ausente, rc 1. Em nenhum caso houve selo, nem com o brief limpo.
- **Git que não lê:** com o git devolvendo erro, a regra nova se cala (`bin/forge_parecer_de_volta.py:32`) e as antigas seguem recusando; com tempo esgotado, não há selo. O silêncio é o declarado no módulo, e a entrega continua recusando.
- **Nomes que chegam ao git:** a branch vai sempre com prefixo `refs/` e depois de `--end-of-options` (`bin/forge-check:2940`), e o caminho vai dentro de `<sha>:<caminho>` (`bin/forge-check:3265`), sem shell. Quatorze formas de branch e doze de caminho (opção, substituição de comando, sintaxe de revisão, `..`, absoluto) não executaram nada nem viraram opção.
- **Link e `..`:** o parecer é lido do objeto no head, nunca do disco; o link versionado não é seguido, e o caminho com `..` não é parecer (`bin/forge_parecer_de_volta.py:56`).
- **Saída:** os três valores impressos passam por `caminho_impresso` (`bin/forge_parecer_de_volta.py:39` e `bin/forge_parecer_de_volta.py:40`). Sequência de terminal, bidi, largura zero e quebras de linha saíram como espaço, numa linha só.
- **Custo:** cada caminho distinto que é parecer custa uma leitura do git, cerca de 3 ms (2000 caminhos, 6,3 s). O teto de 256 KiB do brief (`bin/forge-check:13258`) limita o total; as expressões regulares ficaram em 0,02 s com 250 mil caracteres.
- **Entrega conferida:** só dispensa a recusa a que é da própria branch e não tem código em cima (`bin/forge_parecer_de_volta.py:69` a `bin/forge_parecer_de_volta.py:71`); a dispensa vale só para a regra nova.
- **Testes:** `tests/test_parecer_de_volta.py`, 26 verdes aqui. Suíte e mutação: as do CI no mesmo head.

Observação geral: módulo novo que decide recusa deve ter a mesma proteção de mudança dos demais controles.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sondas locais e o módulo de teste do PR. Varredura de segredos local não rodou (`gitleaks` ausente); o diff não traz credencial, pela leitura.

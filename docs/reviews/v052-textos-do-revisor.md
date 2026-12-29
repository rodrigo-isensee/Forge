---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-textos-do-revisor
commit: c5522603a813854ecbfc87e2281709c5777cc90b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, textos do revisor e do integrador (PR 1943)

## Achados
- A1 (recomendado) skills/checagem-do-brief/por-tema.md:9 · a frase não diz o que fazer quando há bloqueante provado e, ao mesmo tempo, CI vermelho fora do diff; lida ao pé da letra, segura o reprovado que a frase anterior admite com CI pendente. Basta dizer que ela trata do parecer sem bloqueante.
- A2 (recomendado) agents/tech-lead.md:44 · em "marcadas quando ela soma 20 itens", "ela" pode ser lida como a versão, sujeito da frase, e não a `develop`; o número e o gatilho são os mesmos. Voltar a "a `develop`" custa poucos caracteres.
- A3 (recomendado) agents/tech-lead.md:35 · o aviso cita só o `bin/forge-check`; o PR que muda o `bin/forge-fechar` cai na mesma recusa (bin/forge-fechar:649) e fecha do mesmo jeito.

## Parecer
**Aprovado.** As três frases novas batem com as ferramentas, e nenhum dos 11 trechos encurtados tirou ou enfraqueceu regra. As recomendações são de clareza e não seguram o merge.

afrouxamento real: não. Comparado com a develop, nenhuma obrigação, proibição, número, comando ou ID de regra saiu do `agents/tech-lead.md`; só texto muda, e `tests/config.json`, hooks, scripts e testes não estão no diff.

### Trechos encurtados de `agents/tech-lead.md`
Conferidos por leitura do diff palavra a palavra entre a base `369936645a0b` e o `commit:`. São 11 linhas mudadas; na 35 entra também a frase nova.

| Linha | Antes | Depois | Sentido e força |
|---|---|---|---|
| 9 | "tech lead do time. Seu papel: código e modelo..." | "tech lead do time: código e modelo..." | iguais |
| 15 | "O review lê só as regras... e cita a saída" | "Leia só as regras... e cite a saída" | iguais; a ordem ficou direta |
| 35 | "Ele não dispensa portão nem aplica rótulo e recusa a main" | "Não dispensa portão nem aplica rótulo; recusa a main" | iguais; o sujeito segue sendo o `forge-fechar` |
| 36 | "(`R-REVIEW`, skill `trabalho-em-paralelo`)" | "(`R-REVIEW`, `trabalho-em-paralelo`)" | iguais |
| 38 | "você o marca pronto (`gh pr ready`)" | "marque-o pronto (`gh pr ready`)" | iguais |
| 40 | "(skill `esperar-estado`): sai em `MERGED` ou `CLOSED`" | "(`esperar-estado`): até `MERGED` ou `CLOSED`" | iguais; "nunca só pelos checks" ficou |
| 42 | "No repositório Forge (a fábrica)" | "No Forge (a fábrica)" | iguais; nenhum teste, agente, skill ou regra cita o título antigo |
| 44 | "quando a `develop` soma 20 itens" | "quando ela soma 20 itens" | mesma regra, referência menos clara (A2) |
| 49 | "você os cita, sem refazer" | "cite-os, sem refazer" | iguais |
| 50 | "revisa, orienta e faz no máximo ajuste trivial" | "no máximo, ajuste trivial" | o limite é o mesmo; revisar e orientar seguem nas responsabilidades 1 a 3 |
| 52 | "→ skill `contribuir-com-o-forge`" | "→ `contribuir-com-o-forge`" | iguais |

### Frases novas contra as ferramentas
- **Pasta do `forge-mutante`:** certa. O `--help` não traz opção de pasta, e o script parte da pasta atual para achar a raiz do repositório (`git rev-parse --show-toplevel`, bin/forge-mutante:1148, 1397 e 2082).
- **CI vermelho fora do diff:** coerente. O `forge-check pr` recusa o aprovado sem a linha de prova do CI (bin/forge-check:2735), e `R-REVIEW` só deixa reprovar por defeito provado, requisito ou segurança; sem um nem outro, resta relatar. Falta o caso misto (A1).
- **Fechamento de PR que muda o `bin/forge-check`:** certa. O `forge-fechar` compara o `forge-check` ao lado dele com o da `origin/develop` e para se diferem (bin/forge-fechar:758); a correção que ele imprime é a mesma cópia destacada.

### Provas
- `tests/test_jarvis_nucleo.py` e `tests/test_modelos_citados.py`, na cópia de revisão: 50 testes, OK.
- Não verificado: o efeito das frases no comportamento dos agentes, que o PR declara não medido.

Checks do PR lidos com `gh pr checks 1943`, no head igual ao `commit:`; pendente só o que espera o parecer.

- ci: c5522603a813854ecbfc87e2281709c5777cc90b verde

---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-agentes-parecer-envio-unico
commit: 46cd36696a36c8eaff88e8c71c134f423ad8c2d0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, parecer para no commit (PR 1783)

Resumo: quatro agentes passam a dizer "pare no commit e relate a cópia", como a receita `envio-de-parecer.md` já dizia. Só texto de agente, um teste, a spec de mutantes e o fragmento; `skills/`, `bin/`, `hooks/`, `docs/regras/` e `tests/config.json` não mudam contra a develop `b1176a7f2`.

- afrouxamento real: não
- ci: 46cd36696a36c8eaff88e8c71c134f423ad8c2d0 verde

O CI citado é a rodada 51858136321, terminada; a única pendência é `bateria (espera parecer)`, que aguarda os pareceres.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA` no diff; o parecer é exigido pela classe C (texto de agente e teste de controle).

## Respostas às perguntas
1. **Parar no commit deixa parecer sem publicação?** Não. A publicação (`forge-check parecer publicar`) vem antes do commit na mesma frase, nos quatro agentes, e não depende do envio. O que pode atrasar é a chegada do documento à branch. Esse caso falha fechado: sem os pareceres exigidos, o check exigido `bateria` segue pendente, como está neste head.
2. **Permite publicar sem conferência?** Não. O `publicar` não muda. No envio único, `bin/forge-enviar-pareceres` confere antes de juntar: o commit só toca o documento do papel, o texto é o publicado pelo papel neste head, e nenhum parecer exigido ou já publicado falta. Um parecer reprovado e publicado, portanto, não pode ser deixado de fora por essa ferramenta.
3. **Alguma obrigação saiu com as frases encurtadas?** Não:
   - "depois de publicá-lo (...)" para "após (...)": mesma ordem, publicar e só então commitar (quatro agentes);
   - "quando você o escreve" para "se você o escreve", no `security-engineer`: mesma condição; seguem os limites de pasta, a proibição de `aceites/` e de código;
   - "é achado seu" para "é achado", no `qa-engineer`: o sujeito da frase é o QA, e a exigência de um mutante por linha de guarda continua;
   - "parecer só na árvore não vale" segue nos três agentes que a tinham; o do QA não a tinha na develop;
   - a exceção (parecer sozinho na rodada ou junção recusada) está na receita, citada pelo caminho nos quatro.

## Conferido
- Teste novo rodado neste head: 4 testes, verdes. Ele reprova a ordem de enviar em qualquer linha que fale de parecer, exige a parada no commit e a citação da receita.
- Mutação das specs do diff: check verde no CI.
- Segredo, permissão, rede e dependência: nada no diff.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff e do código que confere o envio; nenhuma varredura extra, porque o diff não traz código de produção, workflow nem dependência.

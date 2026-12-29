---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-envio-do-parecer
commit: 769596dc86562e9b46810386c87d9ab2bc7e5d98
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, a linha de envio do parecer no brief gerado (E900.780, PR 1951)

**Veredito:** aprovado, com uma recomendação não explorável.

afrouxamento real: não. No `bin/forge-check` só mudam dois textos (`ENVIO_DO_PARECER` e `ENVIO_LOCAL`) e o valor fixo que completa o nome da cópia publicada; nenhuma conferência, recusa ou lista mudou, e o texto novo pede um passo a mais (publicar) antes do commit.

Diff lido: ec310651ee0971145502711511a7781c49158944..769596dc86562e9b46810386c87d9ab2bc7e5d98.

Gatilhos: controle do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py`).

- ci: 769596dc86562e9b46810386c87d9ab2bc7e5d98 verde

## Achados
- A1 (recomendado) bin/forge-check:12288 · não explorável: a linha manda a segurança levar também o registro de achados recorrentes; o próprio registro permite, mas agents/security-engineer.md:16 limita o commit a docs/security/. Dois textos da fábrica divergem. Correção: alinhar o papel ao registro, ou o inverso.

## Sondas

## O que foi conferido
- **Publicação e autoria:** a linha manda gravar a cópia pelo Write, publicar e só então commitar, e parar se o `publicar` recusar (`bin/forge-check:12285-12292`). É a ordem dos itens 2 a 4 da receita. A linha anterior não citava a publicação.
- **Envio direto:** fica para o parecer sozinho ou a junção recusada, como na receita. A junção também recusa texto diferente do publicado, e aí o envio direto leva o arquivo à branch. Isso não abre caminho: antes o envio direto era o único, e o `forge-check pr` segue lendo a publicação (`bin/forge_pareceres.py:352`), com o sha256 conferido contra o comentário.
- **Commit com dois arquivos:** a junção exige um arquivo só (lido em `bin/forge-enviar-pareceres`, `commit_da_copia`), como a linha avisa. O registro já era livre para o portão antes deste PR (`bin/forge-check:215`).
- **Código fora do repositório de controle:** `ENVIO_LOCAL` diz que ali não se publica e por quê. Não dispensa o parecer nem a conferência do dono do repositório.
- **Nome hostil:** a guarda `interpolacao_segura` continua antes da montagem (`bin/forge-check:12694`). Gerei o brief nos três papéis com 11 branches hostis (separador de comando, substituição, crase, espaço, aspas, quebra de linha, opção no início, subida de pasta e chave de formato) e, no de segurança, com 3 ids de pedido hostis: a linha de envio não sai em nenhum. Dois papéis hostis foram recusados com rc 2. Com valores válidos, ela sai como esperado.
- **Nome do tipo:** vem de uma tabela fechada, com as mesmas três etapas que geram a linha (`bin/forge-check:12364`); não há entrada livre nele.
- **Segredo e caminho pessoal:** nenhum no diff nem na linha gerada; os caminhos novos são relativos ao repositório.

## Detalhe dos achados
A1: severidade informativa, esforço P, dono `tech-lead`. Sem caminho de ataque: o registro é dado de formato fechado, sem texto livre, e já ficava fora da validade do parecer. O efeito é só a dúvida de quem revisa sobre qual texto seguir.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e a mutação do diff terminaram verdes. Pendentes, só `bateria (espera parecer)` e `catraca (espera rótulo)`. Aqui rodaram os três arquivos de teste do brief: 44 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do diff e geração local de briefs com nomes hostis, sem executar o texto gerado. A varredura de segredo não está instalada nesta máquina; o diff foi lido à mão. Não refiz a comparação da conferência do brief com a linha velha e a nova: vale a leitura do diff, que não toca nela, e a suíte do CI.

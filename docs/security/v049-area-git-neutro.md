---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-area-git-neutro
commit: 02330890ec3bc22d93389477c0842bf85d7abba9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3855), salvamento da área de controle (PR 1729)

Escopo lido: o diff de 45234fbe a 02330890 (`bin/forge-check`, `bin/forge-testes`, `tests/test_area_git_neutro.py`, a spec de mutante e o fragmento), mais `bin/forge_git.py`, de onde vêm as conferências, e o corpo do PR.

Gatilhos: controles do Forge (`bin/forge-check`)

**afrouxamento real: não.** O salvamento passa a recusar casos que antes aceitava e nenhuma conferência saiu. O rótulo é pedido só porque `bin/forge-check` é arquivo protegido: é o único caminho que a conferência da catraca lista neste head.

- ci: 02330890ec3bc22d93389477c0842bf85d7abba9 verde

## Achados

## Sondas

## Detalhe dos achados
Sem achado neste diff.

**As leituras da área ficaram no caminho protegido?** Sim. Todo comando de git do salvamento passa por `_git_da_area` (`bin/forge-check:7431`), agora com `GIT_NEUTRO`. Antes da conferência da configuração só roda um `rev-parse`. A conferência vem antes das demais leituras e do `add`, e se repete depois dele (`bin/forge-check:7482` e `:7502`). Leitura que falha recusa.

**Alguma gravação ainda depende da configuração da cópia?** Só do que a lista `PERMITIDAS` aceita: o formato do repositório, o autor e o endereço do `origin`, que segue com a conferência que já tinha. A pasta de ganchos, também aceita, é trocada pela opção neutra. O ramo de destino é fixo no código.

**Seção `hook.*` do git recente:** nenhuma chave dela fica sem tratamento na configuração da cópia. A lista é positiva, então chave desconhecida recusa, sem depender da versão do git. Conferi seis chaves da seção, uma a uma: todas recusadas, nada enviado. A configuração pessoal do usuário não passa por essa lista, por desenho.

**Testes com programa de brinquedo:** seguros e provam o que dizem. Área, remoto e pasta pessoal são temporários, e o programa só cria um arquivo-marca e repassa a entrada. Contra o `bin/forge-check` da base, cinco dos seis testes reprovam; o sexto é o controle da área comum e passa nos dois, como deve. Neste head, os 23 testes de `test_area_git_neutro` e `test_conferencia_registrar` passam. A mutação da spec está verde no CI.

**Corpo do PR:** não diz mais do que deve. Descreve o efeito e a mudança de comportamento, sem passo de exploração.

**Disponibilidade:** área com chave fora da lista deixa de ser salva até o conserto; o aviso traz o comando, mostra só nomes de chave e não muda o código de saída do registro.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura, testes do diff e sondas locais em repositório descartável, com git 2.53; a execução com ganchos definidos por configuração, de versão mais nova, não foi exercitada aqui, só a recusa das chaves. A suíte inteira e a mutação ficam no CI.

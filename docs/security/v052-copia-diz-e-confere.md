---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-diz-e-confere
commit: d952211a9d4265bfb38da2b9ff9be78cc38f603a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, a ferramenta de cópias diz o que faz e confere (E900.972)

Aprovado. A conferência da base ficou mais estrita, nenhuma cópia que hoje fica passa a sair, e a falha no percurso da base recusa a base.

afrouxamento real: nenhum. A base só ganha motivos de recusa; o prazo da espera só cresce, uma vez, e a promoção dela segue com a mesma conferência; a ajuda e o aviso do nome não decidem nada.

- ci: d952211a9d4265bfb38da2b9ff9be78cc38f603a verde

## Gatilhos
Gatilhos: controle do Forge que decide limpeza de cópia e confiança na base de objetos (`bin/forge-copia`)

## Achados
- A1 (recomendado) bin/forge-copia:2853 · não explorável: o percurso confere o alvo direto de um link dentro da base, não o que há abaixo dele; pôr o link exige já escrever na base, e a criação dela não faz link. Se for mexer ali, trate link dentro da base como recusa.

## Sondas

## Detalhe dos achados
Provas em repositório, pasta de casa e base descartáveis (a da montagem, só com leitura em pastas do sistema), com o código da base do PR e o do head lado a lado.

- **Escrita dentro da base** (`bin/forge-copia:2853`, `:2872`): com a permissão real, a escrita em qualquer nível, em pasta ou arquivo, recusa a base (`BaseConferida.test_no_sandbox_a_base_so_vale_sem_escrita_em_nenhum_nivel`). Com montagem só leitura de verdade, medida só na função do percurso: a pasta toda fechada dá sem escrita, e a fechada com uma subpasta gravável dá com escrita.
- **Custo e falha do percurso:** 102 mil entradas em 0,79 s, no processo inteiro. Erro de permissão, de leitura ou de limite de arquivos abertos no meio do percurso recusa a base; nenhum a aceita. Recusada, o clone segue sem ela.
- **Topo de onde a ferramenta roda** (`bin/forge-copia:2339`): entra como mais um lugar conferido; só acrescenta recusa.
- **Nenhuma cópia passa a sair:** com a base recusada só no head, o veredito foi igual ao de antes em cinco estados: cópia limpa, arquivo novo, commit não enviado, referência remota local alterada e cópia sem a ligação com a base.
- **Limite avisado pelo autor** (recusada a base, o git ainda lê o que a própria cópia aponta): severidade baixa, anterior a este PR e fora desta etapa. O diff não o cria nem o aumenta: quem escreve na cópia já controla as referências dela, e a leitura não dá poder novo. Não é achado deste PR.
- **Prazo da espera** (`bin/forge-copia:1273`): recomeça uma vez, quando a espera fica completa; voltar a ficar em escrita não renova. Erro ao ler ou gravar a marca deixa a espera no lugar.
- **Aviso do nome** (`bin/forge-copia:306`): só texto, com o nome escapado e o papel já validado antes; nada é aceito nem recusado por ele.

A1: severidade informativa, esforço P, dono tech-lead.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Rodados aqui: `tests/test_copia_diz_e_confere.py` (13 testes, verdes) e as sondas descartáveis. A suíte e a mutação são as do CI do head. O buscador de segredos não está no ambiente; o diff foi lido inteiro e não traz segredo.

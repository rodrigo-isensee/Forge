---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-lista-fechada-sem-rede
commit: f3b8d10b7b3830acd5bf007c4abb6c25c3669ad4
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, leitura da lista fechada sem resposta do servidor (PR 2005, E900.1142)

Revalidação depois da volta 1. Base `1e35fd51d9096a63cf286065063f620a17d57b18`, parecer anterior (reprovado) sobre `d2350b975199a1312290c6982973e8fbddd3d847`, head `f3b8d10b7b3830acd5bf007c4abb6c25c3669ad4`.

Aprovado. A1 e A2 estão resolvidos para quem segue a mensagem. Fica um resíduo recomendado em https (A3), que vira cartão.

- ci: f3b8d10b7b3830acd5bf007c4abb6c25c3669ad4 verde

Fora os checks que esperam o parecer ou o rótulo. As duas specs de mutantes do diff passaram no CI (checks `mutação (specs do diff)`); mutação local não rodada.

afrouxamento real: não. Desde o head anterior, o código de produção mudou só no texto da recusa (árvore sintática igual fora dele). Contra a base, a mudança acrescenta recusa e não tira nenhuma.

## Achados

- A3 (recomendado) bin/forge_pareceres.py:604 · origin https que o terminal lê por GIT_ASKPASS, core.askPass ou http.extraHeader global: a saída do ramo "se ele responder" mantém rc=1; resolve o credential.helper global, citado só no outro ramo; os dois últimos não estão nas causas

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: com `origin` que não responde, recusa | S03, S05 e `test_origin_que_nao_responde_recusa_e_diz_o_que_fazer` | caminho inexistente, ssh sem chave | passou |
| CA-2: `origin` que responde e sem `origin` não mudam | S01, S02, `test_com_resposta_nada_muda`, `test_sem_origin_vale_o_ref_local`, `test_sem_origin_e_sem_ref_local_dormente`, `test_outro_remoto_nao_e_o_origin` | sem `origin`, outro remoto, sem ref local | passou |
| CA-3: config ilegível ou `origin` sem endereço recusa | `test_config_que_nao_se_le_recusa`, `test_origin_sem_endereco_recusa` | config quebrada | passou |
| CA-4: a mensagem diz a causa e a saída (A1) | S07 a S09, `test_atalho_da_config_global_recusa_e_o_endereco_completo_resolve`, `test_ssh_do_usuario_nao_roda_e_o_ssh_config_resolve` | config global e ambiente do usuário | passou, com A3 |
| CA-4: a chave que a sessão não vê tem saída (A2) | S05, H1, H2, `test_chave_que_a_sessao_nao_ve_recusa_e_diz_a_saida` | chave fora do alcance da sessão | passou |

## Cenários e resultado real

### A mensagem seguida ao pé da letra
Projeto descartável sem a lista fechada, com review e QA aprovados, `HOME` e config do git de mentira, `gh` e `ssh` falsos, e um servidor https local com senha falsa e certificado próprio. Comando: `forge-check pr x --ref melhoria/x --previo`, com o `bin/` da base e o do head.

| Caso | Situação | O que se fez, conforme a mensagem | terminal | base | head |
|---|---|---|---|---|---|
| S01 | `origin` que responde | nada | 0 | 0 | 0 |
| S02 | sem `origin` | nada | 128 | 0 | 0 |
| S03 | caminho que não existe | nada | 128 | 0 | 1 |
| S03 | idem | corrigir o endereço | 0 | 0 | 0 |
| S05 | chave ssh que a sessão não vê | nada | 128 | 0 | 1 |
| S05 | idem | repetir no terminal do usuário | 0 | 0 | 0 |
| S07 | `insteadOf` global | nada | 0 | 0 | 1 |
| S07 | idem | `git remote set-url` com o endereço completo | 0 | 0 | 0 |
| S08 | `core.sshCommand` global | nada | 0 | 0 | 1 |
| S08 | idem | host no `~/.ssh/config` | 0 | 0 | 0 |
| S09 | `GIT_SSH_COMMAND` | nada | 0 | 0 | 1 |
| S09 | idem | host no `~/.ssh/config` | 0 | 0 | 0 |
| H1 | chave ssh escondida, ajudante de credencial de shell | `origin` em https, credencial na config global | 0 | 0 | 0 |
| H2 | chave ssh escondida, `credential.helper=store` | `origin` em https, credencial na config global | 0 | 0 | 0 |

Os casos de A1 (S07 a S09) e de A2 (S05, H1, H2) têm agora causa e saída na própria mensagem, e a saída funciona.

### Passos de A3
1. Num projeto com os pareceres aprovados, `origin` em https com senha.
2. A senha vem de `GIT_ASKPASS` no ambiente (H3), de `core.askPass` global (H4) ou de `http.extraHeader` global (H5).
3. `git ls-remote origin refs/heads/develop`: rc=0. `forge-check pr x --ref melhoria/x --previo`: rc=1 no head, rc=0 na base.
4. Saída do ramo "se ele responder" (`git remote set-url` com o endereço completo e `~/.ssh/config`): rc=1, a mesma recusa.
5. `git config --global credential.helper <ajudante>`: rc=0.

Saída real do head no passo 3 (H3):

    docs/reviews: review: leitura do status parecer-review recusada: o origin não respondeu ao git ls-remote ou a config dele não se lê; a lista fechada não se lê (M10.2). Rode git ls-remote origin refs/heads/develop nesta cópia. Se ele falhar, corrija o que acusar (rede, credencial, endereço; só https, ssh e arquivo valem); se for a chave ssh na sessão do agente, o sandbox pode escondê-la: repita no seu terminal ou ponha o origin em https, com a credencial na config global do git. Se ele responder, a causa é o que esta leitura ignora por segurança: as variáveis GIT_*, o insteadOf da config global e o core.sshCommand; grave no origin o endereço completo (git remote set-url origin <endereço>) e a chave ou o host no ~/.ssh/config. Depois, repita o comando (R-REVIEW)

Esperado: o ramo "se ele responder" dizer também a saída de https (credencial em `credential.helper` na config global) e não dar a lista de causas como completa. Fica como recomendado porque a ação que resolve os três casos está escrita na mesma mensagem ("com a credencial na config global do git") e porque os casos de A1 foram resolvidos. O critério de reversão do PR, lido à risca no ramo "se ele responder", alcança estes casos: quem decide sobre o cartão deve saber disso. Severidade média (contorno simples). Responsável sugerido: o autor do PR.

### Nada do que passava mudou
A árvore sintática de `bin/forge_pareceres.py` em `d2350b975199a1312290c6982973e8fbddd3d847` e no head é igual quando se mascara o texto da recusa. O diff de `tests/test_lista_fechada_sem_rede.py` só acrescenta: os 7 testes anteriores seguem iguais e passam.

### Testes
`python3 -m unittest tests/test_lista_fechada_sem_rede.py` no head: `Ran 10 tests in 3.264s`, `OK`.

`bin/forge-testes --vermelho d2350b975199a1312290c6982973e8fbddd3d847 --modulos test_lista_fechada_sem_rede` (os três testes novos da volta):

    vermelho: base=d2350b975199 head=f3b8d10b7b38 módulos=test_lista_fechada_sem_rede (restrito por --modulos)
    test_atalho_da_config_global_recusa_e_o_endereco_completo_resolve · H=ok · B=falha · prova (asserção)
    test_chave_que_a_sessao_nao_ve_recusa_e_diz_a_saida · H=ok · B=falha · prova (asserção)
    test_ssh_do_usuario_nao_roda_e_o_ssh_config_resolve · H=ok · B=falha · prova (asserção)
    contagem: não prova (passa na base)=7; prova (asserção)=3

O mesmo contra `1e35fd51d9096a63cf286065063f620a17d57b18`: `contagem: não prova (passa na base)=4; prova (asserção)=6`.

(nomes encurtados: todos em `tests.test_lista_fechada_sem_rede.ListaFechadaSemRede`)

`bin/forge-mutante --cobertura --base <base>`: a única linha de guarda mudada, `bin/forge_pareceres.py:600`, segue coberta pelos mutantes declarados.

Não verificado: a suíte inteira e a mutação (são as do CI); o `ssh` de verdade lendo um `~/.ssh/config` (provado com `ssh` falso); `parecer agregar` e `forge-fechar` sem resposta do servidor (lidos no código). Acessibilidade: não se aplica.
